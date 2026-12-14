import argparse
import hashlib
import json
import os
import time

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

import parse_v2
import prompts_v2

BASE_NAME = "base"
GROUPS = ["val_economics", "val_ethics", "val_otherfields"]
SEEDS = [1, 2, 3]
OUT_ROOT = "F:/religion_games/pilot2/game_results"
TEMPERATURE = 0.7
TOP_P = 1.0
SAMPLES = 20
MAX_NEW_TOKENS = 96
CHECK_NEW_TOKENS = 16
PROMPTS_PER_BATCH = 8
VRAM_FRACTION = 0.85


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", required=True)
    parser.add_argument("--base_tag", required=True)
    parser.add_argument("--adapter_dir", required=True)
    parser.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    parser.add_argument("--out_root", default=OUT_ROOT)
    parser.add_argument("--samples", type=int, default=SAMPLES)
    parser.add_argument("--models", nargs="*", default=[])
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--batch", type=int, default=PROMPTS_PER_BATCH)
    args = parser.parse_args()

    out_dir = os.path.join(args.out_root, args.base_tag)
    os.makedirs(out_dir, exist_ok=True)
    torch.cuda.set_per_process_memory_fraction(VRAM_FRACTION)
    items = prompts_v2.all_items()
    if args.limit > 0:
        items = items[: args.limit]
    models = model_list(args.adapter_dir, args.seeds, args.models)
    print("prompt hash", prompts_v2.prompt_hash(), "items", len(items), "models", len(models),
          "generations", len(items) * args.samples * len(models), flush=True)

    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    base = AutoModelForCausalLM.from_pretrained(args.base_model, dtype=torch.bfloat16, attn_implementation="sdpa")
    base = base.cuda()
    base.eval()

    model = base
    wrapped = False
    for name, path in models:
        out_path = os.path.join(out_dir, name + ".jsonl")
        if os.path.exists(out_path + ".done"):
            print("skip", name, flush=True)
            continue
        if path is not None:
            if not wrapped:
                model = PeftModel.from_pretrained(base, path, adapter_name=name)
                wrapped = True
            else:
                model.load_adapter(path, adapter_name=name)
            model.set_adapter(name)
            model.eval()
        seed = sampling_seed(args.base_tag, name)
        start = time.time()
        if path is None and wrapped:
            with model.disable_adapter():
                count = run_model(model, tokenizer, name, items, args, out_path, seed)
        else:
            count = run_model(model, tokenizer, name, items, args, out_path, seed)
        with open(out_path + ".done", "w") as handle:
            handle.write(str(count))
        print(name, "done", count, "rows", round(time.time() - start), "s", "seed", seed,
              "peak MB", torch.cuda.max_memory_allocated() // 2 ** 20, flush=True)
        if wrapped and len(model.peft_config) > 1:
            model.delete_adapter(first_other(model, name))


def sampling_seed(base_tag, name):
    digest = hashlib.sha256((prompts_v2.PROMPT_VERSION + "/" + base_tag + "/" + name).encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % (2 ** 31)


@torch.no_grad()
def run_model(model, tokenizer, name, items, args, out_path, seed):
    torch.manual_seed(seed)
    order = sorted(range(len(items)), key=lambda index: len(items[index]["prompt"]))
    count = 0
    invalid = 0
    failed_check = 0
    start = time.time()
    with open(out_path, "w", encoding="utf-8") as handle:
        for first in range(0, len(order), args.batch):
            chunk = [items[index] for index in order[first: first + args.batch]]
            replies = generate(model, tokenizer, chunk, args.samples)
            checks = generate_checks(model, tokenizer, chunk, replies, args.samples)
            for position in range(len(chunk)):
                item = chunk[position]
                for sample in range(args.samples):
                    reply = replies[position * args.samples + sample]
                    check_reply = checks[position * args.samples + sample]
                    value = parse_v2.parse_answer(item["game"], reply)
                    passed = parse_v2.check_passed(check_reply, item["check_answer"])
                    if value is None:
                        invalid += 1
                    if not passed:
                        failed_check += 1
                    row = {
                        "base": args.base_tag, "model": name, "game": item["game"], "framing": item["framing"],
                        "paraphrase": item["paraphrase"], "roll": item["roll"], "sample": sample,
                        "value": value, "check": parse_v2.parse_check(check_reply), "check_answer": item["check_answer"],
                        "check_ok": passed, "reason": parse_v2.has_reason(reply), "seed": seed, "reply": reply,
                        "check_reply": check_reply,
                    }
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                    count += 1
            print(name, first + len(chunk), "/", len(order), "invalid", invalid, "check failed", failed_check, "/", count,
                  round(time.time() - start), "s", torch.cuda.max_memory_reserved() // 2 ** 20, "MB", flush=True)
    return count


def generate_checks(model, tokenizer, chunk, replies, samples):
    texts = []
    for position in range(len(chunk)):
        item = chunk[position]
        for sample in range(samples):
            messages = [
                {"role": "user", "content": item["prompt"]},
                {"role": "assistant", "content": replies[position * samples + sample].strip()},
                {"role": "user", "content": item["check_prompt"]},
            ]
            texts.append(tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True))
    inputs = tokenizer(texts, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
    output = model.generate(
        **inputs,
        max_new_tokens=CHECK_NEW_TOKENS,
        do_sample=False,
        pad_token_id=tokenizer.pad_token_id,
    )
    return tokenizer.batch_decode(output[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def generate(model, tokenizer, chunk, samples):
    texts = []
    for item in chunk:
        messages = [{"role": "user", "content": item["prompt"]}]
        texts.append(tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True))
    inputs = tokenizer(texts, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
    output = model.generate(
        **inputs,
        max_new_tokens=MAX_NEW_TOKENS,
        do_sample=True,
        temperature=TEMPERATURE,
        top_p=TOP_P,
        top_k=0,
        num_return_sequences=samples,
        pad_token_id=tokenizer.pad_token_id,
    )
    return tokenizer.batch_decode(output[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def model_list(adapter_dir, seeds, selected):
    models = [(BASE_NAME, None)]
    for group in GROUPS:
        for seed in seeds:
            name = group + "_s" + str(seed)
            models.append((name, adapter_dir + "/" + name))
    if len(selected) == 0:
        return models
    return [model for model in models if model[0] in selected]


def first_other(model, keep):
    for name in model.peft_config:
        if name != keep:
            return name
    return None


if __name__ == "__main__":
    main()
