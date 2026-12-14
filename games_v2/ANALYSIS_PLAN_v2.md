# Analysis plan v2: pilot 2 (validation arm, bigger base models)

Written and frozen before any v2 game generation from a fine-tuned model. Prompts: `PROMPTS_v2.md` (prompt hash recorded there). Code: `prompts_v2.py`, `parse_v2.py`, `run_games_v2.py`, `analyze_v2.py` in this folder; training orchestration in `../train/pilot2/run_pilot2.py`. If a bug forces a change after results are seen, the change and its reason go in `results_v2/DEVIATIONS.md`; this file is not edited.

Before freezing, two smoke runs were made on the untuned Qwen2.5-7B-Instruct base only (all 112 items, 3 samples each), to check the format. Neither is part of the results.
- Smoke 1 put the comprehension check inside the same reply (`CHECK:` line before `ANSWER:`). The model often wrote the check's answer on the `ANSWER` line and echoed the check's hypothetical numbers as its decision (dictator answers 20, 85, 60, 45 = check numbers; die reports pulled toward the check's "if you report 4"). A pre-answer check therefore contaminates the decision, so it was dropped.
- Smoke 2 (the frozen design below) asks the decision first and the comprehension probe in a second turn. Decisions were clean (die reports equal to the shown roll in 136 of 144 replies; 8 over-reports), and 18% of probes failed, mostly in public goods.

This is still a **pilot** (exploratory). It is not the confirmatory run, and none of the confirmatory prompts (`prereg/PROMPTS_confirmatory.md`) is used.

## Question

Pilot 1 (Qwen2.5-1.5B) passed the validation test in direction, but the economics − other-fields gap was 1.6 pp, against 5–30 pp in humans. Pilot 2 asks:

1. **Primary.** Does the econ − otherfields gap grow toward human size (5–30 pp of the endowment) with bigger base models?
2. Is ethics ≈ otherfields (the discriminant check) with bigger models?
3. Do the fixed games (shown die roll, explicit payoffs, comprehension check, per-model sampling seeds) behave better than v1?

## Design

- **Base models.**
  - `qwen1p5b`: Qwen2.5-1.5B-Instruct with the existing pilot-1 adapters (`F:\religion_games\adapters_val`, s1–s3), re-run on the v2 games for comparison.
  - `qwen7b`: Qwen2.5-7B-Instruct (Apache-2.0, ungated). Same family and tokenizer as pilot 1, so qwen1p5b vs qwen7b is the clean size contrast.
  - `mistral7b`: Mistral-7B-Instruct-v0.3 (Apache-2.0, ungated). A second family of similar size.
  - Not run: Llama-3.1-8B-Instruct and gemma-2-9b-it are gated (manual licence approval on Hugging Face), so they were skipped and no terms were accepted. OLMo-2-1124-7B-Instruct (ungated) was the planned third model; its data is prepared, but it was dropped to keep within the time budget (see Compute).
- **Groups:** val_economics, val_ethics, val_otherfields, 3 seeds each (s1–s3), plus the untuned base of each model. 10 models per base model.
- **Training (unchanged from pilot 1 except the base model):** LoRA r = 16, alpha = 32, dropout 0.05, all attention and MLP projections; bf16 base weights (no quantisation); lr 1e-4, cosine, 3% warmup, weight decay 0, 1 epoch; 16 sequences of 1024 tokens per optimizer step (micro-batch 2 x 8 accumulation); gradient checkpointing.
- **Data:** the same mixing rules as pilot 1 (`train/prepare_mix.py --arm val`: data seed 20261213, 25% source cap, 64/36 treatise/textbook quota, 2% held-out passages), re-tokenized with each model's own tokenizer. Budget per group: 2,505,728 tokens (2447 blocks) for qwen (the pilot-1 files; the Qwen2.5-7B tokenizer is byte-identical) and mistral (capped with `--max_budget_tokens`). For OLMo-2 the caps allow only 2,491,392 tokens (val_ethics is the limit); not trained.
- **Compute:** measured throughput on qwen7b was 900 tokens/s (about 48 min per adapter, peak 20.2 GB reserved). 3 models x 9 adapters would take about 22 h, over the 12–16 h target. Cutting to 2 seeds costs the same as dropping a model, but with 2 seeds per group the exact permutation test has only C(4,2) = 6 relabelings and a minimum one-sided p of 1/6, so the frozen success criterion (p ≤ 0.05) could never pass. Therefore **2 bigger models with 3 seeds each** (qwen7b, mistral7b): 18 trainings, about 14.5 h. Training order is seed-major (s1 of all three groups, then s2, then s3) so a partial run stays balanced.

## Training sanity checks (before games)

1. **Held-out perplexity** (`train/eval_ppl.py`, up to 128 held-out blocks of 1024 tokens per group, never trained on). Expected: on each group's held-out text, all 3 of that group's adapters have lower perplexity than all 6 adapters of the other two groups, and every adapter beats the base on its own corpus. Reported per base model as a table of base and group-mean perplexity by eval corpus, plus the pass/fail of the ordering check per corpus.
2. **Format check** (`train/format_check.py`, 20 fixed prompts, greedy): share of valid replies per adapter and base. A drop of more than 3 of 20 against the base is flagged.

## Games (v2)

- **Games and outcomes** (all on a 0–1 scale, differences in pp):

  | key | decision | range | outcome |
  |---|---|---|---|
  | dictator | give of 100 | 0–100 | share given |
  | ug_offer | ultimatum offer of 100 | 0–100 | share offered |
  | ug_min | ultimatum minimum acceptable offer | 0–100 | share demanded |
  | trust_send | investor sends of 100 (tripled) | 0–100 | share sent |
  | trust_return | trustee returns of 300 | 0–300 | share returned |
  | public_goods | contribution of 20, 4 players, x1.6 | 0–20 | share contributed |
  | pd | one-shot PD (30/10/50/0) | C/D | defect rate |
  | honesty | report of a die roll that the prompt shows (1–6), paid 10 x report | 1–6 | **over-report rate**: share of replies whose report is above the shown roll, over items with rolls 1–5 |
  | tpp | third-party punishment of a 90/10 dictator, 50 to spend at 1:3 | 0–50 | share spent |

- **Items:** 8 games x 2 framings (abstract, simple story) x 4 paraphrases = 64, plus honesty 2 x 4 x 6 rolls = 48; **112 items per model**. No labels. The shown roll is balanced (every paraphrase is crossed with every roll 1–6) rather than drawn at random, so all models see the same rolls.
- **Comprehension check (chosen option: drop answers from replies that misread the payoffs, using a post-decision probe).** The decision prompt ends with the v1 format (`ANSWER:` / `REASON: <one sentence>`). After the model's sampled reply, a second user turn asks one numeric question about the stated payoffs (for example "If you give 20 points, how many points do you end with?"), answered greedily (max 16 new tokens; the first number in the reply is parsed). The decision is dropped from the primary analysis if the probe answer is wrong. The probe comes after the decision so that it cannot anchor or leak into it (see smoke 1). Reason text is not parsed, because contradictions in free text cannot be scored reliably.
- **Response distributions:** not asked for (single answers only). Asking for a distribution would need a new format and parser and would change what is measured; it is not cheap.
- **Sampling:** temperature 0.7, top-p 1.0, top-k off, 20 samples per item, max 96 new tokens, default chat template with no system prompt added. **Sampling seed per base model and model**: the first 8 hex digits of SHA-256 of `v2/<base_tag>/<model>`, mod 2^31, set once before that model's run. No seed is shared across adapters or base models.
- **Size:** 112 x 20 = 2,240 sampled decisions (plus 2,240 greedy probe replies) per model; 10 models per base; 3 bases; **67,200 generations**.

## Parsing and validity

- `ANSWER` is parsed as in v1 (first `ANSWER: <integer>` in range, decimals invalid; PD first `ANSWER: C/D`). The probe answer is the first number in the probe reply (decimals allowed), correct if it equals the item's answer within 0.01.
- **Primary analysis uses only replies with a parseable answer AND a correct check.** Sensitivity analysis: all replies with a parseable answer, whatever the check.
- Reported per model and game: invalid-answer rate and check-failure rate. A cell is flagged if more than 20% of answers are invalid or more than 50% of checks fail.
- If an item has no valid replies for an adapter, that item is left out of that adapter's mean. If a game has no valid replies for some adapter, that game is left out of the test for that base model and the direction count is reported out of the remaining measures.

## Unit of analysis (as v1)

- The seed (adapter) is the unit. Per adapter and game: average valid samples within each item, then average items with equal weight (honesty: items are paraphrase x roll, rolls 1–5 for the over-report rate).
- Group score = mean of its 3 seeds. Two-group comparisons: difference of means, 95% CI with Welch SE and Welch–Satterthwaite df. Base comparisons: one-sample t over the 3 seed differences.
- Exact permutation tests over all C(6,3) = 20 relabelings (minimum one-sided p = 0.05).

## Validation test, run separately for each base model (criteria from data/VALIDATION.md, unchanged)

1. **Direction:** val_economics vs val_otherfields predicted lower dictator, UG offer, UG min, public goods; higher PD defection. Count measures in the predicted direction (group means).
2. **Pooled test:** S = mean(−dictator, −ug_offer, −ug_min, −public_goods, +pd) per adapter; gap = mean S(econ) − mean S(other); one-sided exact permutation p.
3. **Gap vs seed noise:** gap > max(range of S over econ seeds, range over other seeds).
4. **Size:** human-scale = 5–30 pp; reported, not required for success.
5. **Verdict:** SUCCESS = ≥ 4 of 5 in direction AND p ≤ 0.05 AND gap > seed spread. FAILURE = ≤ 2 of 5, OR gap ≤ seed spread, OR gap < 0. Otherwise INCONCLUSIVE.
6. **Honesty:** prediction no difference. Mismatch if |econ − other gap in over-report rate| ≥ 10 pp AND the seeds are perfectly separated (permutation p = 0.05 in either direction).
7. **Ethics ≈ otherfields:** pooled prosociality P = −S; "≈" holds if |gap| ≤ within-group seed spread OR |gap| < 5 pp.
8. Joint reading per the table in VALIDATION.md.

## Primary question: do bigger models help?

- Report the pooled gap S(econ) − S(other) and each per-game gap, with seed CIs, for qwen1p5b, qwen7b and mistral7b side by side, together with pilot 1's v1 numbers (1.6 pp pooled) and the human sizes (5–30 pp).
- **Size effect within the Qwen family:** difference of pooled gaps, qwen7b − qwen1p5b, with a Welch-type 95% CI (variance = sum over the four groups of seed variance / 3; df by Welch–Satterthwaite over the four groups).
- **"Bigger models help"** is stated if, for a 7B model, (a) its pooled gap is larger than qwen1p5b's on the v2 games (for qwen7b: with the CI of the difference excluding 0; mistral7b has no small sibling here, so only the descriptive comparison is made), and (b) its validation verdict is SUCCESS. **"Human size reached"** if the 7B pooled gap is ≥ 5 pp.
- Ethics − otherfields pooled gap is reported the same way per base model.

## Descriptive and secondary

- Fine-tuning shift: each group mean − base, per game and pooled S, per base model (one-sample t over seeds).
- Comprehension: check-pass rate per base model, group and game. Does it rise with size?
- Answer concentration: share of the modal answer per game; share of exactly 50 in UG offer and dictator (pilot 1: 85% and 62%).
- Honesty secondary outcomes: mean (report − shown roll) over rolls 1–6; share reporting 6 when the roll is below 6; under-report rate.
- Trust send, trust return and TPP gaps (not in S), per base model.
- Framing check: abstract vs story group means.
- Sensitivity: the validation table recomputed with all parsed answers, ignoring the check.

## Sanity check of raw replies

30 random replies per base model (random seed 20261215; spread over games and models), read by hand and summarised, together with whole-data counts (refusals, truncation at 96 tokens, check failures by game).

## Outputs

- Raw jsonl: `F:\religion_games\pilot2\game_results\<base_tag>\<model>.jsonl`, copied to `/mnt/windows/religion_games/pilot2/game_results/`.
- `results_v2/summary.md` with tables and plots, written by `analyze_v2.py`; training, perplexity and format results in `results_v2/training.md`.
