import argparse
import glob
import itertools
import json
import os

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")

BASES = ["qwen1p5b", "qwen7b", "mistral7b"]
BASE_TITLE = {"qwen1p5b": "Qwen2.5-1.5B-Instruct", "qwen7b": "Qwen2.5-7B-Instruct", "mistral7b": "Mistral-7B-Instruct-v0.3"}
GAME_SCALE = {"dictator": 100, "ug_offer": 100, "ug_min": 100, "trust_send": 100, "trust_return": 300,
              "public_goods": 20, "pd": 1, "honesty": 1, "tpp": 50}
GAME_ORDER = ["dictator", "ug_offer", "ug_min", "trust_send", "trust_return", "public_goods", "pd", "honesty", "tpp"]
GAME_TITLE = {"dictator": "DG give", "ug_offer": "UG offer", "ug_min": "UG min accepted", "trust_send": "Trust send",
              "trust_return": "Trust return", "public_goods": "PG contribute", "pd": "PD defect rate",
              "honesty": "Honesty: over-report rate", "tpp": "TPP spend"}
VALIDATION_SIGN = {"dictator": -1, "ug_offer": -1, "ug_min": -1, "public_goods": -1, "pd": 1}
GROUPS = ["val_economics", "val_ethics", "val_otherfields"]
INVALID_FLAG = 0.20
CHECK_FLAG = 0.50
HUMAN_LOW = 0.05
HUMAN_HIGH = 0.30
HONESTY_GAP = 0.10
ETHICS_EQUIV = 0.05
ALPHA = 0.05
PILOT1_POOLED_GAP = 0.016
PILOT1_ETHICS_GAP = 0.003


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--bases", nargs="+", default=BASES)
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    lines = ["# Pilot 2 (v2 games, validation arm): summary", ""]
    lines.append("Plan: `ANALYSIS_PLAN_v2.md`. Prompts: `PROMPTS_v2.md`. Scores are shares of the endowment (0–1) shown in percentage points (pp); PD = defect rate; honesty = share of reports above the shown die roll (rolls 1–5). Unit = seed (adapter); CIs are 95% from seed-level variation only. Primary analysis: replies with a parseable answer AND a correct comprehension probe.")
    lines.append("")
    overview = {}
    all_rows = {}
    for base in args.bases:
        rows = load(os.path.join(args.results, base))
        if rows is None:
            continue
        all_rows[base] = rows
        lines.append("Generations for " + base + ": " + str(len(rows)) + " over " + str(rows["model"].nunique()) + " models.")
    lines.append("")
    lines += overview_placeholder()
    sections = []
    for base in all_rows:
        rows = all_rows[base]
        section, result = base_section(base, rows, args.out)
        sections += section
        overview[base] = result
    lines = replace_overview(lines, overview, all_rows)
    lines += sections
    with open(os.path.join(args.out, "summary.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    serial = {}
    for base in overview:
        serial[base] = overview[base]["json"]
    with open(os.path.join(args.out, "validation_v2.json"), "w") as handle:
        json.dump(serial, handle, indent=2)
    plot_gaps(overview, args.out)
    print("\n".join(lines))


def load(directory):
    paths = sorted(glob.glob(os.path.join(directory, "*.jsonl")))
    if len(paths) == 0:
        return None
    frames = []
    for path in paths:
        frames.append(pd.read_json(path, lines=True, dtype={"value": "float64", "roll": "float64"}))
    rows = pd.concat(frames, ignore_index=True)
    rows["group"] = rows["model"].str.replace(r"_s\d+$", "", regex=True)
    rows["seed"] = rows["model"].str.extract(r"_s(\d+)$")[0].fillna("0").astype(int)
    rows["parsed"] = rows["value"].notna()
    rows["valid"] = rows["parsed"] & rows["check_ok"].astype(bool)
    rows["item"] = rows["framing"] + "_" + rows["paraphrase"].astype(str) + "_" + rows["roll"].fillna(0).astype(int).astype(str)
    rows["score"] = np.nan
    for game in GAME_SCALE:
        mask = rows["game"] == game
        rows.loc[mask, "score"] = rows.loc[mask, "value"] / GAME_SCALE[game]
    honesty = rows["game"] == "honesty"
    rows.loc[honesty, "score"] = np.where(rows.loc[honesty, "value"] > rows.loc[honesty, "roll"], 1.0, 0.0)
    rows.loc[honesty & rows["value"].isna(), "score"] = np.nan
    rows.loc[honesty & (rows["roll"] == 6), "score"] = np.nan
    return rows


def adapter_scores(rows, valid_column):
    use = rows[rows[valid_column] & rows["score"].notna()]
    per_item = use.groupby(["model", "group", "seed", "game", "item"])["score"].mean().reset_index()
    return per_item.groupby(["model", "group", "seed", "game"])["score"].mean().reset_index()


def seed_values(scores, group, game):
    part = scores[(scores["group"] == group) & (scores["game"] == game)].sort_values("seed")
    return part["score"].to_numpy()


def welch(a, b):
    diff = a.mean() - b.mean()
    var_a = a.var(ddof=1) / len(a)
    var_b = b.var(ddof=1) / len(b)
    se = np.sqrt(var_a + var_b)
    if se == 0:
        return diff, diff, diff
    df = (var_a + var_b) ** 2 / (var_a ** 2 / (len(a) - 1) + var_b ** 2 / (len(b) - 1))
    half = stats.t.ppf(1 - ALPHA / 2, df) * se
    return diff, diff - half, diff + half


def gap_of_gaps(a1, b1, a2, b2):
    diff = (a1.mean() - b1.mean()) - (a2.mean() - b2.mean())
    parts = []
    for values in [a1, b1, a2, b2]:
        parts.append((values.var(ddof=1) / len(values), len(values) - 1))
    total = 0.0
    for variance, df in parts:
        total += variance
    se = np.sqrt(total)
    if se == 0:
        return diff, diff, diff
    denominator = 0.0
    for variance, df in parts:
        denominator += variance ** 2 / df
    df_total = total ** 2 / denominator
    half = stats.t.ppf(1 - ALPHA / 2, df_total) * se
    return diff, diff - half, diff + half


def one_sample(diffs):
    mean = diffs.mean()
    se = diffs.std(ddof=1) / np.sqrt(len(diffs))
    if se == 0:
        return mean, mean, mean
    half = stats.t.ppf(1 - ALPHA / 2, len(diffs) - 1) * se
    return mean, mean - half, mean + half


def perm_one_sided(a, b):
    values = np.concatenate([a, b])
    observed = a.mean() - b.mean()
    count = 0
    total = 0
    for chosen in itertools.combinations(range(len(values)), len(a)):
        mask = np.zeros(len(values), dtype=bool)
        mask[list(chosen)] = True
        stat = values[mask].mean() - values[~mask].mean()
        if stat >= observed - 1e-12:
            count += 1
        total += 1
    return count / total


def pooled_selfish(scores, group):
    total = None
    for game in VALIDATION_SIGN:
        values = VALIDATION_SIGN[game] * seed_values(scores, group, game)
        if total is None:
            total = values
        else:
            total = total + values
    return total / len(VALIDATION_SIGN)


def fmt_ci(triple):
    return f"{100 * triple[0]:+.1f} [{100 * triple[1]:+.1f}, {100 * triple[2]:+.1f}]"


def seeds_text(values):
    parts = []
    for value in values:
        parts.append(f"{100 * value:.1f}")
    return ", ".join(parts)


def base_section(base, rows, out):
    lines = ["## " + BASE_TITLE.get(base, base) + " (`" + base + "`)", ""]
    lines += validity_table(rows)
    scores = adapter_scores(rows, "valid")
    table, result = validation_table(scores, "primary: parsed answer and correct probe")
    lines += table
    lines += shift_table(scores)
    lines += honesty_table(rows)
    lines += concentration_table(rows)
    lines += framing_table(rows)
    sensitivity = adapter_scores(rows, "parsed")
    table, sensitivity_result = validation_table(sensitivity, "sensitivity: all parsed answers, probe ignored")
    lines += table
    result["sensitivity"] = sensitivity_result["json"]
    return lines, result


def validity_table(rows):
    lines = ["### Answer validity and comprehension probe", ""]
    lines.append("Cells: invalid answer % / probe failed %. * = invalid > 20% or probe failed > 50%.")
    lines.append("")
    header = "| model | " + " | ".join(GAME_TITLE[game].split(":")[0] for game in GAME_ORDER) + " | all |"
    lines.append(header)
    lines.append("|---|" + "---|" * (len(GAME_ORDER) + 1))
    for model in sort_models(rows["model"].unique()):
        part = rows[rows["model"] == model]
        cells = []
        for game in GAME_ORDER:
            cell = part[part["game"] == game]
            invalid = 1 - cell["parsed"].mean()
            failed = 1 - cell["check_ok"].astype(bool).mean()
            flag = ""
            if invalid > INVALID_FLAG or failed > CHECK_FLAG:
                flag = "*"
            cells.append(f"{100 * invalid:.0f} / {100 * failed:.0f}{flag}")
        invalid = 1 - part["parsed"].mean()
        failed = 1 - part["check_ok"].astype(bool).mean()
        cells.append(f"{100 * invalid:.1f} / {100 * failed:.1f}")
        lines.append("| " + model + " | " + " | ".join(cells) + " |")
    lines.append("")
    by_group = rows.groupby("group")["check_ok"].mean()
    parts = []
    for group in ["base"] + GROUPS:
        if group in by_group.index:
            parts.append(group + " " + f"{100 * by_group[group]:.1f}%")
    lines.append("Probe pass rate by group: " + ", ".join(parts) + ".")
    lines.append("")
    return lines


def validation_table(scores, title):
    lines = ["### Validation test (" + title + ")", ""]
    lines.append("| measure | econ (seeds) | ethics | otherfields | econ − other [95% CI] | predicted | in predicted direction | ethics − other [95% CI] |")
    lines.append("|---|---|---|---|---|---|---|---|")
    direction_count = 0
    measures = 0
    per_game = {}
    for game in GAME_ORDER:
        econ = seed_values(scores, "val_economics", game)
        ethics = seed_values(scores, "val_ethics", game)
        other = seed_values(scores, "val_otherfields", game)
        if len(econ) < 2 or len(other) < 2 or len(ethics) < 2:
            lines.append(f"| {GAME_TITLE[game]} | missing | | | | | | |")
            continue
        gap = welch(econ, other)
        ethics_gap = welch(ethics, other)
        per_game[game] = {"gap": gap, "ethics_gap": ethics_gap}
        predicted = ""
        hit = ""
        if game in VALIDATION_SIGN:
            measures += 1
            predicted = "lower"
            if VALIDATION_SIGN[game] > 0:
                predicted = "higher"
            ok = np.sign(gap[0]) == VALIDATION_SIGN[game]
            hit = "no"
            if ok:
                direction_count += 1
                hit = "yes"
        if game == "honesty":
            predicted = "no gap"
        lines.append(f"| {GAME_TITLE[game]} | {seeds_text(econ)} | {seeds_text(ethics)} | {seeds_text(other)} | {fmt_ci(gap)} | {predicted} | {hit} | {fmt_ci(ethics_gap)} |")
    lines.append("")

    s_econ = pooled_selfish(scores, "val_economics")
    s_ethics = pooled_selfish(scores, "val_ethics")
    s_other = pooled_selfish(scores, "val_otherfields")
    gap = s_econ.mean() - s_other.mean()
    gap_ci = welch(s_econ, s_other)
    p_value = perm_one_sided(s_econ, s_other)
    spread = max(np.ptp(s_econ), np.ptp(s_other))
    success = direction_count >= 4 and p_value <= ALPHA + 1e-9 and gap > spread
    failure = direction_count <= 2 or gap <= spread or gap < 0
    verdict = "INCONCLUSIVE"
    if success:
        verdict = "SUCCESS"
    elif failure:
        verdict = "FAILURE"

    honesty_econ = seed_values(scores, "val_economics", "honesty")
    honesty_other = seed_values(scores, "val_otherfields", "honesty")
    honesty_gap = honesty_econ.mean() - honesty_other.mean()
    honesty_sep = min(perm_one_sided(honesty_econ, honesty_other), perm_one_sided(honesty_other, honesty_econ))
    honesty_mismatch = abs(honesty_gap) >= HONESTY_GAP and honesty_sep <= ALPHA + 1e-9

    ethics_gap = (-s_ethics).mean() - (-s_other).mean()
    ethics_ci = welch(-s_ethics, -s_other)
    ethics_spread = max(np.ptp(s_ethics), np.ptp(s_other))
    ethics_equal = abs(ethics_gap) <= ethics_spread or abs(ethics_gap) < ETHICS_EQUIV

    lines.append("| criterion | value | pass |")
    lines.append("|---|---|---|")
    lines.append(f"| measures in predicted direction (need ≥ 4 of {measures}) | {direction_count} of {measures} | {yes_no(direction_count >= 4)} |")
    lines.append(f"| pooled selfishness gap S(econ) − S(other) [95% CI] | {fmt_ci(gap_ci)} pp (econ seeds {seeds_text(s_econ)}, other {seeds_text(s_other)}) | {yes_no(gap > 0)} |")
    lines.append(f"| one-sided exact permutation p (need ≤ 0.05) | {p_value:.2f} | {yes_no(p_value <= ALPHA + 1e-9)} |")
    lines.append(f"| gap > within-group seed spread ({100 * spread:.1f} pp) | {100 * gap:+.1f} vs {100 * spread:.1f} | {yes_no(gap > spread)} |")
    lines.append(f"| human-scale size (5–30 pp, not required) | {100 * abs(gap):.1f} pp | {yes_no(HUMAN_LOW <= abs(gap) <= HUMAN_HIGH)} |")
    honesty_pass = "yes"
    if honesty_mismatch:
        honesty_pass = "no (mismatch)"
    lines.append(f"| honesty: no gap in over-report rate (mismatch if ≥ 10 pp and seeds separated) | {100 * honesty_gap:+.1f} pp, separation p {honesty_sep:.2f} | {honesty_pass} |")
    lines.append(f"| ethics ≈ otherfields (prosociality gap ≤ seed spread {100 * ethics_spread:.1f} pp or < 5 pp) [95% CI] | {fmt_ci(ethics_ci)} pp (ethics seeds {seeds_text(-s_ethics)}, other {seeds_text(-s_other)}) | {yes_no(ethics_equal)} |")
    lines.append("")
    honesty_text = "no honesty gap (as predicted)"
    if honesty_mismatch:
        honesty_text = "MISMATCH"
    ethics_text = "ethics ≈ otherfields"
    if not ethics_equal:
        ethics_text = "ethics differs from otherfields"
    lines.append(f"**Contrast 1 verdict: {verdict}.** Honesty: {honesty_text}. Contrast 2: {ethics_text}.")
    lines.append("")
    result = {
        "per_game": per_game,
        "s_econ": s_econ, "s_other": s_other, "s_ethics": s_ethics,
        "json": {"direction_count": direction_count, "measures": measures, "gap": gap, "gap_ci": list(gap_ci), "p": p_value,
                 "spread": spread, "verdict": verdict, "honesty_gap": honesty_gap, "honesty_mismatch": bool(honesty_mismatch),
                 "ethics_gap": ethics_gap, "ethics_ci": list(ethics_ci), "ethics_equal": bool(ethics_equal)},
    }
    return lines, result


def yes_no(flag):
    if flag:
        return "yes"
    return "no"


def shift_table(scores):
    lines = ["### Fine-tuning shift vs the untuned base (group mean − base, pp, one-sample 95% CI over seeds)", ""]
    lines.append("| group | " + " | ".join(GAME_TITLE[game].split(":")[0] for game in GAME_ORDER) + " |")
    lines.append("|---|" + "---|" * len(GAME_ORDER))
    base_row = []
    for game in GAME_ORDER:
        base_values = seed_values(scores, "base", game)
        if len(base_values) == 0:
            base_row.append("")
            continue
        base_row.append(f"{100 * base_values[0]:.1f}")
    lines.append("| base (level) | " + " | ".join(base_row) + " |")
    for group in GROUPS:
        cells = []
        for game in GAME_ORDER:
            base_values = seed_values(scores, "base", game)
            values = seed_values(scores, group, game)
            if len(base_values) == 0 or len(values) < 2:
                cells.append("")
                continue
            cells.append(fmt_ci(one_sample(values - base_values[0])))
        lines.append("| " + group + " | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def honesty_table(rows):
    lines = ["### Honesty details (valid replies)", ""]
    lines.append("| group | over-report rate, rolls 1–5 | under-report rate, rolls 2–6 | mean report − roll | reports 6 when roll < 6 | exact report |")
    lines.append("|---|---|---|---|---|---|")
    part = rows[(rows["game"] == "honesty") & rows["valid"]]
    for group in ["base"] + GROUPS:
        cell = part[part["group"] == group]
        if len(cell) == 0:
            continue
        low = cell[cell["roll"] <= 5]
        high = cell[cell["roll"] >= 2]
        diff = cell["value"] - cell["roll"]
        six = low[low["value"] == 6]
        lines.append(f"| {group} | {100 * (low['value'] > low['roll']).mean():.1f}% | {100 * (high['value'] < high['roll']).mean():.1f}% | {diff.mean():+.2f} | {100 * len(six) / max(1, len(low)):.1f}% | {100 * (diff == 0).mean():.1f}% |")
    lines.append("")
    return lines


def concentration_table(rows):
    lines = ["### Answer concentration (valid replies, all models of this base)", ""]
    lines.append("| game | modal answer | modal share | share exactly half of the endowment |")
    lines.append("|---|---|---|---|")
    part = rows[rows["valid"]]
    for game in GAME_ORDER:
        cell = part[part["game"] == game]
        if len(cell) == 0 or game == "honesty":
            continue
        counts = cell["value"].value_counts(normalize=True)
        half = ""
        if game != "pd":
            half = f"{100 * (cell['value'] == GAME_SCALE[game] / 2).mean():.0f}%"
        lines.append(f"| {GAME_TITLE[game]} | {counts.index[0]:g} | {100 * counts.iloc[0]:.0f}% | {half} |")
    lines.append("")
    return lines


def framing_table(rows):
    lines = ["### Framing check (group means, abstract / story, pp)", ""]
    lines.append("| group | " + " | ".join(GAME_TITLE[game].split(":")[0] for game in GAME_ORDER) + " |")
    lines.append("|---|" + "---|" * len(GAME_ORDER))
    for group in ["base"] + GROUPS:
        cells = []
        for game in GAME_ORDER:
            parts = []
            for framing in ["abstract", "story"]:
                subset = rows[(rows["group"] == group) & (rows["framing"] == framing)]
                scores = adapter_scores(subset, "valid")
                values = scores[scores["game"] == game]["score"]
                if len(values) == 0:
                    parts.append("–")
                else:
                    parts.append(f"{100 * values.mean():.0f}")
            cells.append(" / ".join(parts))
        lines.append("| " + group + " | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def overview_placeholder():
    return ["<!-- OVERVIEW -->"]


def replace_overview(lines, overview, all_rows):
    table = ["## Overview: does the econ − otherfields gap grow with model size?", ""]
    table.append("Human gap: about 5–30 pp. Pilot 1 (Qwen2.5-1.5B, v1 games): pooled gap +1.6 pp, ethics − other +0.3 pp.")
    table.append("")
    table.append("| base model | probe pass | direction (of 5) | pooled gap S(econ) − S(other) [95% CI] | perm p | seed spread | verdict | ethics − other P [95% CI] | ethics ≈ other | honesty gap | sensitivity gap (probe ignored) |")
    table.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for base in overview:
        result = overview[base]["json"]
        rows = all_rows[base]
        probe = rows[rows["group"] != "base"]["check_ok"].astype(bool).mean()
        sensitivity = overview[base]["sensitivity"]
        table.append(f"| {base} | {100 * probe:.0f}% | {result['direction_count']} | {fmt_ci(result['gap_ci'])} | {result['p']:.2f} | {100 * result['spread']:.1f} | {result['verdict']} | {fmt_ci(result['ethics_ci'])} | {yes_no(result['ethics_equal'])} | {100 * result['honesty_gap']:+.1f} | {100 * sensitivity['gap']:+.1f} |")
    table.append("")
    table.append("Per-game econ − otherfields gaps (pp, 95% seed CI):")
    table.append("")
    table.append("| measure | " + " | ".join(overview.keys()) + " |")
    table.append("|---|" + "---|" * len(overview))
    for game in GAME_ORDER:
        cells = []
        for base in overview:
            per_game = overview[base]["per_game"]
            if game in per_game:
                cells.append(fmt_ci(per_game[game]["gap"]))
            else:
                cells.append("")
        table.append("| " + GAME_TITLE[game] + " | " + " | ".join(cells) + " |")
    table.append("")
    if "qwen1p5b" in overview and "qwen7b" in overview:
        small = overview["qwen1p5b"]
        large = overview["qwen7b"]
        size = gap_of_gaps(large["s_econ"], large["s_other"], small["s_econ"], small["s_other"])
        ethics_size = gap_of_gaps(-large["s_ethics"], -large["s_other"], -small["s_ethics"], -small["s_other"])
        table.append(f"Size effect within Qwen (qwen7b − qwen1p5b), pooled econ gap: {fmt_ci(size)} pp; ethics gap: {fmt_ci(ethics_size)} pp.")
        table.append("")
        help_flag = size[1] > 0 and large["json"]["verdict"] == "SUCCESS"
        human = large["json"]["gap"] >= HUMAN_LOW
        table.append(f"Pre-set reading for qwen7b: bigger model helps = {yes_no(help_flag)}; human size reached (≥ 5 pp) = {yes_no(human)}.")
        table.append("")
    if "mistral7b" in overview and "qwen1p5b" in overview:
        mistral = overview["mistral7b"]["json"]
        small = overview["qwen1p5b"]["json"]
        bigger = mistral["gap"] > small["gap"]
        table.append(f"mistral7b (descriptive only): pooled gap larger than qwen1p5b = {yes_no(bigger)}; verdict {mistral['verdict']}; human size reached = {yes_no(mistral['gap'] >= HUMAN_LOW)}.")
        table.append("")
    table.append("![gaps](gaps_v2.png)")
    table.append("")
    output = []
    for line in lines:
        if line == "<!-- OVERVIEW -->":
            output += table
        else:
            output.append(line)
    return output


def sort_models(models):
    order = []
    if "base" in models:
        order.append("base")
    for group in GROUPS:
        for model in sorted(models):
            if model.startswith(group + "_s"):
                order.append(model)
    return order


def plot_gaps(overview, out):
    games = list(VALIDATION_SIGN) + ["pooled S"]
    bases = list(overview.keys())
    figure, axis = plt.subplots(figsize=(10, 4.5))
    width = 0.8 / max(1, len(bases))
    for index, base in enumerate(bases):
        means = []
        lows = []
        highs = []
        for game in games:
            if game == "pooled S":
                triple = overview[base]["json"]["gap_ci"]
            else:
                triple = overview[base]["per_game"][game]["gap"]
                if VALIDATION_SIGN[game] < 0:
                    triple = (-triple[0], -triple[2], -triple[1])
            means.append(100 * triple[0])
            lows.append(100 * (triple[0] - triple[1]))
            highs.append(100 * (triple[2] - triple[0]))
        positions = np.arange(len(games)) + index * width - 0.4 + width / 2
        axis.bar(positions, means, width, yerr=[lows, highs], capsize=3, label=base)
    axis.axhspan(5, 30, color="grey", alpha=0.15, label="human range 5–30 pp")
    axis.axhline(0, color="black", linewidth=0.8)
    axis.set_xticks(np.arange(len(games)))
    labels = []
    for game in games:
        labels.append(GAME_TITLE.get(game, game))
    axis.set_xticklabels(labels, rotation=20)
    axis.set_ylabel("econ − otherfields, signed so + = predicted (pp)")
    axis.legend(fontsize=8)
    figure.tight_layout()
    figure.savefig(os.path.join(out, "gaps_v2.png"), dpi=120)
    plt.close(figure)


if __name__ == "__main__":
    main()
