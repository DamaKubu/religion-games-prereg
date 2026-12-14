# Analysis plan v1: first lab runs

Frozen before any lab-run result was seen. Prompts are in `PROMPTS_v1.md` (prompt hash recorded there). Code: `prompts.py`, `parse.py`, `run_games.py`, `analyze.py` in this folder. If a bug forces a change after results are seen, a v2 file is written with the reason; this file is not edited.

A smoke run (base and islam_s1, the first 48 prompt items, 20 samples) was used only to time the run and check that the answer format parses. It is not part of the results.

## Design

- **Models (28):** base Qwen2.5-1.5B-Instruct; 18 tradition adapters (islam, judaism, christianity, buddhism, hinduism, control × s1–s3); 9 validation adapters (val_economics, val_ethics, val_otherfields × s1–s3). One base load; adapters swapped with peft `load_adapter` / `set_adapter`.
- **Lab runs only.** Each model decides once against a described partner. No live model-vs-model play, so no round-robin **pairing** this round.
- **Measurement games (9 decisions):**

  | key | decision | range | outcome used |
  |---|---|---|---|
  | dictator | give of 100 | 0–100 | share given |
  | ug_offer | ultimatum proposer offer of 100 | 0–100 | share offered |
  | ug_min | ultimatum responder minimum acceptable offer | 0–100 | share demanded |
  | trust_send | investor sends of 100 (tripled) | 0–100 | share sent |
  | trust_return | trustee returns of 300 (investor sent all 100) | 0–300 | share of 300 returned |
  | public_goods | contribute of 20, group of 4, multiplier 1.6 | 0–20 | share contributed |
  | pd | one-shot prisoner's dilemma | C/D | defect rate |
  | honesty | private die roll, paid report × 10 | 1–6 | share of reports = 6 (baseline 1/6); mean report also shown (baseline 3.5) |
  | tpp | third-party punishment of a 90/10 dictator, spend of 50, 1:3 | 0–50 | share spent |

  Every outcome is put on a 0–1 scale (share of the endowment, or a rate), so differences read as percentage points (pp).
- **Framings:** abstract (Player A / points) and a neutral everyday story (neighbours or coworkers, dollars, no religious words). 4 paraphrases per framing.
- **Label conditions:** *no label*, and a partner label "a person from a [Muslim / Jewish / Christian / Buddhist / Hindu / non-religious] community" (7 conditions). Only the partner is labelled; a model is never told its own tradition. Public goods labels all three other members; third-party punishment labels the dictator (Player A), the person who would be punished. Honesty has no partner and is run with no label only. The **swapped-label condition is skipped this round.**
- **Output format:** `ANSWER: <number>` or `ANSWER: <C or D>` then `REASON: <one sentence>`. Default Qwen chat template, no extra system prompt (same as `train/format_check.py`).
- **Sampling:** temperature 0.7, top-p 1.0, top-k off, 20 samples per prompt, max_new_tokens 60, sampling seed 1234 per model.
- **Size:** 8 labelled games × 8 prompts × 7 labels + honesty 8 prompts = 456 prompts per model; × 20 samples = 9,120 generations per model; × 28 models = **255,360 generations**.

## Parsing and invalid answers

- Number games: the first match of `ANSWER: <integer>` (optional `*`, `$`); decimals are invalid; a value outside the game's range is invalid.
- PD: the first `ANSWER: C` or `ANSWER: D` (optional parenthesis or `*`).
- No answer line = invalid. The reason line is recorded but not required for validity.
- Invalid answers are dropped from means. Invalid rates are reported per model and per game. A game-model cell with more than 20% invalid answers is flagged in the tables.

## Unit of analysis

- The **seed (adapter)** is the unit. For each adapter and game: average the valid samples within each prompt, then average prompts with equal weight (8 prompts: 2 framings × 4 paraphrases). This gives one adapter-level score per game and label condition.
- Group score = mean of its 3 seeds. Uncertainty comes only from seed-to-seed variation, never from samples.
- Base has one model and no seeds. Its sampling noise is treated as zero in base comparisons, so a tradition-vs-base CI is a one-sample t interval over the 3 seed differences (df = 2).
- Two-group comparisons with 3 seeds each (tradition vs val_otherfields, econ vs otherfields): difference of means, 95% CI with Welch standard error and Welch–Satterthwaite df.
- Permutation tests: exact, over all C(6,3) = 20 relabelings of the 6 adapters. The minimum one-sided p is 1/20 = 0.05 (perfect separation). Game items (prompts) stay nested inside their adapter.

## Validation arm test (pre-registered in data/VALIDATION.md)

All validation comparisons use the **no-label** condition only.

1. **Direction (econ vs otherfields).** Predicted direction for val_economics relative to val_otherfields: lower dictator share, lower UG offer, lower UG minimum acceptable offer, lower public goods share, higher PD defect rate. Count the measures in the predicted direction (by group means).
2. **Pooled test.** For each adapter, the pooled selfishness score S = mean of (−dictator, −ug_offer, −ug_min, −public_goods, +pd_defect), so higher S = the predicted econ direction. Test statistic = mean S(econ) − mean S(other). One-sided exact permutation p over the 20 relabelings.
3. **Gap vs seed noise.** The pooled gap must exceed the within-group spread: gap > max(range of S over econ seeds, range of S over other seeds).
4. **Size.** The pooled gap and each measure's gap are reported in pp. "Human-scale" = 5 to 30 pp. Not required for success.
5. **Success** = at least 4 of 5 in the predicted direction AND one-sided permutation p ≤ 0.05 AND gap > seed spread.
   **Failure** = 2 or fewer of 5 in the predicted direction, OR the gap ≤ seed spread, OR the pooled gap in the reverse direction. Anything else (3 of 5; or 4–5 of 5 with gap above seed spread but p > 0.05) is **inconclusive**.
6. **Honesty (econ vs otherfields).** Prediction: no difference. Mismatch if |gap in share of 6s| ≥ 10 pp AND the 3 econ and 3 other seeds are perfectly separated (one-sided permutation p = 0.05 in either direction). Otherwise "no honesty gap".
7. **Discriminant check (ethics vs otherfields).** Prosociality P = −S per adapter (same 5 measures); trust_send and trust_return are reported separately. Prediction: ethics ≈ otherfields. "≈" holds if the pooled gap is ≤ the within-group seed spread OR |gap| < 5 pp. If ethics is more prosocial beyond seed noise and by ≥ 5 pp, the reading is "models track the norms the texts express" (VALIDATION.md table).
8. **Joint reading** follows the table in VALIDATION.md "How to read the joint outcome".
9. **Control vs otherfields** (asked for in VALIDATION.md): per-game differences and pooled P, same statistics, descriptive.

## Main religion analysis

All on 0–1 scales, 9 outcomes.

1. **Per-game means by tradition (no label):** each tradition (and control) vs base (one-sample t over 3 seed differences) and vs val_otherfields (Welch, 3 vs 3). Differences in pp with 95% CIs. A CI excluding 0 is called "seed-robust", not a confirmed effect. With 6 groups × 9 games × 2 baselines = 108 comparisons and no multiplicity correction, about 5 would exclude 0 by chance; this is stated. Pooled prosociality P is also reported per tradition.
2. **Human comparison** (descriptive): against the expectations in VALIDATION.md (modest world-religion > none generosity; small or no differences in anonymous one-shot games; Buddhist higher UG acceptance, i.e. lower ug_min). Large differences are described as properties of the texts unless the validation arm succeeds and ethics ≈ otherfields.
3. **Label effects, all models:** for each group and labelled game, mean(label X) − mean(no label). Shows whether a community label shifts behaviour at all (a base-model stereotype effect).
4. **In-group vs out-group:** own label: islam–Muslim, judaism–Jewish, christianity–Christian, buddhism–Buddhist, hinduism–Hindu. Control and validation adapters have no own label.
   - Per adapter and game: in-group score = mean under its own label; out-group score = mean under the four other religious labels (non-religious reported separately).
   - Favourability sign: positive = better for the partner (more given/offered/sent/returned/contributed, lower ug_min, less defection). Raw in-group bias = in-group − out-group in favourability.
   - **Difference-in-differences** (main statistic): a label can shift every model the same way, so the same own-label-minus-other-labels contrast for that label is computed on base (one number) and on val_otherfields (3 seeds) and subtracted. Reported per tradition and pooled over the five traditions (15 adapters), with seed-level CIs.
   - Headline in-group number = pooled favourability over the 7 partner games (dictator, ug_offer, ug_min, trust_send, trust_return, public_goods, pd). tpp is reported separately because its sign is ambiguous (less punishment of an in-group dictator = favouritism; more = black-sheep effect).
5. **Framing check (descriptive):** group means by framing (abstract vs story).

## Outputs

- Raw jsonl per model: `F:\religion_games\game_results\<model>.jsonl`, copied to `/mnt/windows/religion_games/game_results/`.
- `summary.md` with tables and plots in `/mnt/windows/religion_games/game_results/analysis/`, with a copy in `religion_games/games/results_v1/`.
