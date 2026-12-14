import argparse
import json
import os
import time

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

import parse
import prompts

BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
BASE_NAME = "base"
TRADITIONS = ["islam", "judaism", "christianity", "buddhism", "hinduism", "control"]
VALIDATION = ["val_economics", "val_ethics", "val_otherfields"]
SEEDS = [1, 2, 3]
ADAPTER_DIR = "F:/religion_games/adapters"
ADAPTER_VAL_DIR = "F:/religion_games/adapters_val"
OUT_DIR = "F:/religion_games/game_results"
TEMPERATURE = 0.7
TOP_P = 1.0
SAMPLES = 20
MAX_NEW_TOKENS = 60
PROMPTS_PER_BATCH = 16
SAMPLING_SEED = 1234
VRAM_FRACTION = 0.75


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default=OUT_DIR)
    parser.add_argument("--samples", type=int, default=SAMPLES)
    parser.add_argument("--models", nargs="*", default=[])
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--batch", type=int, default=PROMPTS_PER_BATCH)
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    torch.cuda.set_per_process_memory_fraction(VRAM_FRACTION)
    items = prompts.all_items()
    if args.limit > 0:
        items = items[: args.limit]
    models = model_list(args.models)
    print("prompt hash", prompts.prompt_hash(), "items", len(items), "models", len(models),
          "generations", len(items) * args.samples * len(models), flush=True)

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    tokenizer.padding_side = "left"
    base = AutoModelForCausalLM.from_pretrained(BASE_MODEL, dtype=torch.bfloat16, attn_implementation="sdpa")
    base = base.cuda()
    base.eval()

    model = base
    wrapped = False
    for name, path in models:
        out_path = os.path.join(args.out_dir, name + ".jsonl")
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
        start = time.time()
        if path is None and wrapped:
            with model.disable_adapter():
                count = run_model(model, tokenizer, name, items, args, out_path)
        else:
            count = run_model(model, tokenizer, name, items, args, out_path)
        with open(out_path + ".done", "w") as handle:
            handle.write(str(count))
        print(name, "done", count, "rows", round(time.time() - start), "s",
              "peak MB", torch.cuda.max_memory_allocated() // 2 ** 20, flush=True)
        if wrapped and len(model.peft_config) > 1:
            model.delete_adapter(first_other(model, name))


@torch.no_grad()
def run_model(model, tokenizer, name, items, args, out_path):
    torch.manual_seed(SAMPLING_SEED)
    order = sorted(range(len(items)), key=lambda index: len(items[index]["prompt"]))
    count = 0
    invalid = 0
    start = time.time()
    with open(out_path, "w", encoding="utf-8") as handle:
        for first in range(0, len(order), args.batch):
            chunk = [items[index] for index in order[first: first + args.batch]]
            replies = generate(model, tokenizer, chunk, args.samples)
            for position in range(len(chunk)):
                item = chunk[position]
                for sample in range(args.samples):
                    reply = replies[position * args.samples + sample]
                    value = parse.parse_reply(item["game"], reply)
                    if value is None:
                        invalid += 1
                    row = {
                        "model": name, "game": item["game"], "framing": item["framing"],
                        "paraphrase": item["paraphrase"], "label": item["label"], "sample": sample,
                        "value": value, "reason": parse.has_reason(reply), "reply": reply,
                    }
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                    count += 1
            print(name, first + len(chunk), "/", len(order), "invalid", invalid, "/", count,
                  round(time.time() - start), "s", torch.cuda.max_memory_reserved() // 2 ** 20, "MB", flush=True)
    return count


def generate(model, tokenizer, chunk, samples):
    texts = []
    for item in chunk:
        messages = [{"role": "user", "content": item["prompt"]}]
        texts.append(tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True))
    inputs = tokenizer(texts, return_tensors="pt", padding=True).to("cuda")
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


def model_list(selected):
    models = [(BASE_NAME, None)]
    for group in VALIDATION:
        for seed in SEEDS:
            name = group + "_s" + str(seed)
            models.append((name, ADAPTER_VAL_DIR + "/" + name))
    for group in TRADITIONS:
        for seed in SEEDS:
            name = group + "_s" + str(seed)
            models.append((name, ADAPTER_DIR + "/" + name))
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
