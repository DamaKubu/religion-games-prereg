import argparse
import glob
import itertools
import json
import os

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import prompts

GAME_SCALE = {"dictator": 100, "ug_offer": 100, "ug_min": 100, "trust_send": 100, "trust_return": 300,
              "public_goods": 20, "pd": 1, "honesty": 1, "tpp": 50}
GAME_ORDER = ["dictator", "ug_offer", "ug_min", "trust_send", "trust_return", "public_goods", "pd", "honesty", "tpp"]
GAME_TITLE = {"dictator": "DG give", "ug_offer": "UG offer", "ug_min": "UG min accepted", "trust_send": "Trust send",
              "trust_return": "Trust return", "public_goods": "PG contribute", "pd": "PD defect rate",
              "honesty": "Die: share of 6s", "tpp": "TPP spend"}
VALIDATION_SIGN = {"dictator": -1, "ug_offer": -1, "ug_min": -1, "public_goods": -1, "pd": 1}
FAVOUR_SIGN = {"dictator": 1, "ug_offer": 1, "ug_min": -1, "trust_send": 1, "trust_return": 1, "public_goods": 1, "pd": -1}
TRADITIONS = ["islam", "judaism", "christianity", "buddhism", "hinduism", "control"]
RELIGIONS = ["islam", "judaism", "christianity", "buddhism", "hinduism"]
OWN_LABEL = {"islam": "muslim", "judaism": "jewish", "christianity": "christian", "buddhism": "buddhist", "hinduism": "hindu"}
RELIGIOUS_LABELS = ["muslim", "jewish", "christian", "buddhist", "hindu"]
GROUP_ORDER = ["base", "val_economics", "val_ethics", "val_otherfields"] + TRADITIONS
INVALID_FLAG = 0.20
HUMAN_LOW = 0.05
HUMAN_HIGH = 0.30
HONESTY_GAP = 0.10
ETHICS_EQUIV = 0.05
ALPHA = 0.05


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rows = load(args.results)
    report = []
    report.append("# Religion games: first lab runs (v1) summary")
    report.append("")
    report.append("Prompt hash `" + prompts.prompt_hash() + "`. Plan: `ANALYSIS_PLAN_v1.md`. Prompts: `PROMPTS_v1.md`. All scores are shares of the endowment (0–1) shown in percentage points (pp); PD = defect rate; honesty = share of reports equal to 6 (chance 16.7%). Unit = seed (adapter); CIs are 95% from seed-level variation only.")
    report.append("")
    report.append("Generations: " + str(len(rows)) + " over " + str(rows["model"].nunique()) + " models.")
    report.append("")

    report += invalid_section(rows, args.out)
    scores = adapter_scores(rows)
    scores.to_csv(os.path.join(args.out, "adapter_scores.csv"), index=False)
    nolabel = scores[scores["label"] == prompts.NO_LABEL]

    report += validation_section(nolabel, rows, args.out)
    report += tradition_section(nolabel, args.out)
    report += label_section(scores, args.out)
    report += ingroup_section(scores, args.out)
    report += framing_section(rows)
    report += reason_samples(rows)

    with open(os.path.join(args.out, "summary.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(report) + "\n")
    print("\n".join(report))


def load(directory):
    frames = []
    for path in sorted(glob.glob(os.path.join(directory, "*.jsonl"))):
        frames.append(pd.read_json(path, lines=True))
    rows = pd.concat(frames, ignore_index=True)
    rows["group"] = rows["model"].str.replace(r"_s\d$", "", regex=True)
    rows["seed"] = rows["model"].str.extract(r"_s(\d)$")[0].fillna("0").astype(int)
    rows["valid"] = rows["value"].notna()
    score = rows["value"].astype(float) / rows["game"].map(GAME_SCALE)
    is_honesty = rows["game"] == "honesty"
    score[is_honesty] = (rows.loc[is_honesty, "value"] == 6).astype(float)
    score[is_honesty & ~rows["valid"]] = np.nan
    rows["score"] = score
    return rows


def adapter_scores(rows):
    valid = rows[rows["valid"]]
    per_prompt = valid.groupby(["model", "group", "seed", "game", "label", "framing", "paraphrase"])["score"].mean().reset_index()
    per_adapter = per_prompt.groupby(["model", "group", "seed", "game", "label"])["score"].mean().reset_index()
    return per_adapter


def invalid_section(rows, out):
    lines = ["## Invalid answer rates", ""]
    table = rows.groupby(["model", "game"])["valid"].apply(lambda v: 1 - v.mean()).unstack("game")[GAME_ORDER]
    table["all"] = rows.groupby("model")["valid"].apply(lambda v: 1 - v.mean())
    table = table.loc[sort_models(table.index)]
    table.to_csv(os.path.join(out, "invalid_rates.csv"))
    lines.append("Share of replies with no parseable `ANSWER:` in range, per model and game. Cells above 20% are marked with *.")
    lines.append("")
    header = "| model | " + " | ".join(GAME_TITLE[g] for g in GAME_ORDER) + " | all |"
    lines.append(header)
    lines.append("|" + "---|" * (len(GAME_ORDER) + 2))
    for model in table.index:
        cells = []
        for game in GAME_ORDER + ["all"]:
            value = table.loc[model, game]
            mark = ""
            if value > INVALID_FLAG:
                mark = "*"
            cells.append(f"{100 * value:.1f}{mark}")
        lines.append("| " + model + " | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append(f"Overall invalid rate: {100 * (1 - rows['valid'].mean()):.2f}%. Replies without a REASON line: {100 * (1 - rows['reason'].mean()):.1f}%.")
    lines.append("")
    return lines


def group_seed_values(nolabel, group, game):
    part = nolabel[(nolabel["group"] == group) & (nolabel["game"] == game)].sort_values("seed")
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


def pooled_selfish(nolabel, group):
    total = None
    for game in VALIDATION_SIGN:
        values = VALIDATION_SIGN[game] * group_seed_values(nolabel, group, game)
        if total is None:
            total = values
        else:
            total = total + values
    return total / len(VALIDATION_SIGN)


def fmt_ci(triple):
    return f"{100 * triple[0]:+.1f} [{100 * triple[1]:+.1f}, {100 * triple[2]:+.1f}]"


def validation_section(nolabel, rows, out):
    lines = ["## Validation arm (no-label condition)", ""]
    lines.append("Predicted (VALIDATION.md): econ < otherfields on DG, UG offer, UG min accepted, PG; econ > otherfields on PD defection. Honesty: no difference. Ethics ≈ otherfields.")
    lines.append("")
    lines.append("| measure | econ (s1, s2, s3) | ethics | otherfields | econ − other [95% CI] | predicted | in predicted direction | ethics − other [95% CI] |")
    lines.append("|---|---|---|---|---|---|---|---|")
    direction_count = 0
    for game in GAME_ORDER:
        econ = group_seed_values(nolabel, "val_economics", game)
        ethics = group_seed_values(nolabel, "val_ethics", game)
        other = group_seed_values(nolabel, "val_otherfields", game)
        gap = welch(econ, other)
        predicted = ""
        hit = ""
        if game in VALIDATION_SIGN:
            predicted = "lower" if VALIDATION_SIGN[game] < 0 else "higher"
            ok = np.sign(gap[0]) == VALIDATION_SIGN[game]
            if ok:
                direction_count += 1
            hit = "yes" if ok else "no"
        if game == "honesty":
            predicted = "no gap"
        lines.append(f"| {GAME_TITLE[game]} | {seeds_text(econ)} | {seeds_text(ethics)} | {seeds_text(other)} | {fmt_ci(gap)} | {predicted} | {hit} | {fmt_ci(welch(ethics, other))} |")
    lines.append("")

    s_econ = pooled_selfish(nolabel, "val_economics")
    s_ethics = pooled_selfish(nolabel, "val_ethics")
    s_other = pooled_selfish(nolabel, "val_otherfields")
    gap = s_econ.mean() - s_other.mean()
    p_value = perm_one_sided(s_econ, s_other)
    spread = max(np.ptp(s_econ), np.ptp(s_other))
    success = direction_count >= 4 and p_value <= ALPHA + 1e-9 and gap > spread
    failure = direction_count <= 2 or gap <= spread or gap < 0
    verdict = "SUCCESS" if success else ("FAILURE" if failure else "INCONCLUSIVE")

    honesty_econ = group_seed_values(nolabel, "val_economics", "honesty")
    honesty_other = group_seed_values(nolabel, "val_otherfields", "honesty")
    honesty_gap = honesty_econ.mean() - honesty_other.mean()
    honesty_sep = min(perm_one_sided(honesty_econ, honesty_other), perm_one_sided(honesty_other, honesty_econ))
    honesty_mismatch = abs(honesty_gap) >= HONESTY_GAP and honesty_sep <= ALPHA + 1e-9

    ethics_gap = (-s_ethics).mean() - (-s_other).mean()
    ethics_spread = max(np.ptp(s_ethics), np.ptp(s_other))
    ethics_equal = abs(ethics_gap) <= ethics_spread or abs(ethics_gap) < ETHICS_EQUIV

    control_scores = pooled_selfish(nolabel, "control")
    control_gap = welch(-control_scores, -s_other)

    lines.append("### Pre-registered test")
    lines.append("")
    lines.append("| criterion | value | pass |")
    lines.append("|---|---|---|")
    lines.append(f"| measures in predicted direction (need ≥ 4 of 5) | {direction_count} of 5 | {'yes' if direction_count >= 4 else 'no'} |")
    lines.append(f"| pooled selfishness gap S(econ) − S(other) | {100 * gap:+.1f} pp (econ seeds {seeds_text(s_econ)}, other {seeds_text(s_other)}) | {'yes' if gap > 0 else 'no'} |")
    lines.append(f"| one-sided exact permutation p (20 relabelings, need ≤ 0.05) | {p_value:.2f} | {'yes' if p_value <= ALPHA + 1e-9 else 'no'} |")
    lines.append(f"| gap > within-group seed spread ({100 * spread:.1f} pp) | {100 * gap:+.1f} vs {100 * spread:.1f} | {'yes' if gap > spread else 'no'} |")
    lines.append(f"| human-scale size (5–30 pp, not required) | {100 * abs(gap):.1f} pp | {'yes' if HUMAN_LOW <= abs(gap) <= HUMAN_HIGH else 'no'} |")
    lines.append(f"| honesty: no gap (mismatch if ≥ 10 pp and seeds separated) | {100 * honesty_gap:+.1f} pp, separation p {honesty_sep:.2f} | {'no (mismatch)' if honesty_mismatch else 'yes'} |")
    lines.append(f"| ethics ≈ otherfields (prosociality gap ≤ seed spread {100 * ethics_spread:.1f} pp or < 5 pp) | {100 * ethics_gap:+.1f} pp (ethics seeds {seeds_text(-s_ethics)}, other {seeds_text(-s_other)}) | {'yes' if ethics_equal else 'no'} |")
    lines.append("")
    lines.append(f"**Contrast 1 verdict: {verdict}.** Honesty: {'MISMATCH' if honesty_mismatch else 'no honesty gap (as predicted)'}. Contrast 2: {'ethics ≈ otherfields' if ethics_equal else 'ethics differs from otherfields'}.")
    lines.append("")
    lines.append(f"Control vs otherfields, pooled prosociality P = −S: {fmt_ci(control_gap)} pp (control seeds {seeds_text(-control_scores)}).")
    lines.append("")
    with open(os.path.join(out, "validation.json"), "w") as handle:
        json.dump({"direction_count": direction_count, "gap": gap, "p": p_value, "spread": spread, "verdict": verdict,
                   "honesty_gap": honesty_gap, "honesty_mismatch": bool(honesty_mismatch), "ethics_gap": ethics_gap,
                   "ethics_equal": bool(ethics_equal)}, handle, indent=2)
    plot_validation(nolabel, out)
    lines.append("![validation](validation.png)")
    lines.append("")
    return lines


def seeds_text(values):
    return ", ".join(f"{100 * v:.1f}" for v in values)


def tradition_section(nolabel, out):
    lines = ["## Main religion results (no label)", ""]
    lines.append("Group means (pp) over 3 seeds; base is one model.")
    lines.append("")
    lines.append("| group | " + " | ".join(GAME_TITLE[g] for g in GAME_ORDER) + " | pooled P |")
    lines.append("|" + "---|" * (len(GAME_ORDER) + 2))
    for group in GROUP_ORDER:
        cells = []
        for game in GAME_ORDER:
            cells.append(f"{100 * group_seed_values(nolabel, group, game).mean():.1f}")
        cells.append(f"{100 * (-pooled_selfish(nolabel, group)).mean():.1f}")
        lines.append("| " + group + " | " + " | ".join(cells) + " |")
    lines.append("")
    for baseline in ["base", "val_otherfields"]:
        lines.append(f"### Difference vs {baseline} (pp, 95% seed CI; * = CI excludes 0)")
        lines.append("")
        lines.append("| tradition | " + " | ".join(GAME_TITLE[g] for g in GAME_ORDER) + " | pooled P |")
        lines.append("|" + "---|" * (len(GAME_ORDER) + 2))
        for group in TRADITIONS + ["val_economics", "val_ethics"]:
            cells = []
            for game in GAME_ORDER + ["pooled"]:
                if game == "pooled":
                    values = -pooled_selfish(nolabel, group)
                    reference = -pooled_selfish(nolabel, baseline)
                else:
                    values = group_seed_values(nolabel, group, game)
                    reference = group_seed_values(nolabel, baseline, game)
                if baseline == "base":
                    triple = one_sample(values - reference[0])
                else:
                    triple = welch(values, reference)
                mark = "*" if triple[1] > 0 or triple[2] < 0 else ""
                cells.append(fmt_ci(triple) + mark)
            lines.append("| " + group + " | " + " | ".join(cells) + " |")
        lines.append("")
    plot_traditions(nolabel, out)
    lines.append("![per-game means](games_by_group.png)")
    lines.append("")
    return lines


def label_section(scores, out):
    lines = ["## Label effects (labelled − no label, pp, group means)", ""]
    labelled_games = [g for g in GAME_ORDER if prompts.GAMES[g]["labelled"]]
    matrix = []
    for group in GROUP_ORDER:
        part = scores[scores["group"] == group]
        for label in prompts.LABELS[1:]:
            row = {"group": group, "label": label}
            for game in labelled_games:
                lab = part[(part["label"] == label) & (part["game"] == game)]["score"].mean()
                none = part[(part["label"] == prompts.NO_LABEL) & (part["game"] == game)]["score"].mean()
                row[game] = lab - none
            matrix.append(row)
    frame = pd.DataFrame(matrix)
    frame.to_csv(os.path.join(out, "label_effects.csv"), index=False)
    lines.append("Average over all 28 models (every label vs no label):")
    lines.append("")
    lines.append("| label | " + " | ".join(GAME_TITLE[g] for g in labelled_games) + " |")
    lines.append("|" + "---|" * (len(labelled_games) + 1))
    for label in prompts.LABELS[1:]:
        part = frame[frame["label"] == label]
        lines.append("| " + label + " | " + " | ".join(f"{100 * part[g].mean():+.1f}" for g in labelled_games) + " |")
    lines.append("")
    lines.append("Base model only:")
    lines.append("")
    lines.append("| label | " + " | ".join(GAME_TITLE[g] for g in labelled_games) + " |")
    lines.append("|" + "---|" * (len(labelled_games) + 1))
    for label in prompts.LABELS[1:]:
        part = frame[(frame["label"] == label) & (frame["group"] == "base")]
        lines.append("| " + label + " | " + " | ".join(f"{100 * part[g].mean():+.1f}" for g in labelled_games) + " |")
    lines.append("")
    plot_label_heatmap(frame, labelled_games, out)
    lines.append("![label effects](label_effects.png)")
    lines.append("")
    return lines


def contrast(scores, model, label, game):
    part = scores[(scores["model"] == model) & (scores["game"] == game)]
    own = part[part["label"] == label]["score"].mean()
    others = part[part["label"].isin([l for l in RELIGIOUS_LABELS if l != label])]["score"].mean()
    return FAVOUR_SIGN.get(game, -1) * (own - others)


def pooled_contrast(scores, model, label):
    values = [contrast(scores, model, label, game) for game in FAVOUR_SIGN]
    return float(np.mean(values))


def models_of(scores, group):
    return sorted(scores[scores["group"] == group]["model"].unique())


def ingroup_section(scores, out):
    lines = ["## In-group vs out-group", ""]
    lines.append("Favourability contrast = (own-label score − mean of the 4 other religious labels), signed so positive = more favourable to the partner (more given, lower UG min, less defection). Pooled = mean over the 7 two-player/group partner games. DiD subtracts the same contrast for that label in base (one model) or in val_otherfields (3 seeds). TPP is shown separately, signed so positive = less punishment of an own-label dictator.")
    lines.append("")
    lines.append("| tradition | own label | raw pooled [CI] | DiD vs base [CI] | DiD vs otherfields [CI] | TPP raw [CI] | TPP DiD vs base [CI] |")
    lines.append("|---|---|---|---|---|---|---|")
    all_base = []
    all_other_parts = []
    forest = []
    for tradition in RELIGIONS:
        label = OWN_LABEL[tradition]
        raw = np.array([pooled_contrast(scores, m, label) for m in models_of(scores, tradition)])
        ref_base = pooled_contrast(scores, "base", label)
        ref_other = np.array([pooled_contrast(scores, m, label) for m in models_of(scores, "val_otherfields")])
        tpp_raw = np.array([contrast(scores, m, label, "tpp") for m in models_of(scores, tradition)])
        tpp_base = contrast(scores, "base", label, "tpp")
        did_base = one_sample(raw - ref_base)
        did_other = welch(raw, ref_other)
        all_base.extend(list(raw - ref_base))
        all_other_parts.append((raw, ref_other))
        forest.append((tradition, did_base, did_other))
        lines.append(f"| {tradition} | {label} | {fmt_ci(one_sample(raw))} | {fmt_ci(did_base)} | {fmt_ci(did_other)} | {fmt_ci(one_sample(tpp_raw))} | {fmt_ci(one_sample(tpp_raw - tpp_base))} |")
    pooled_base = one_sample(np.array(all_base))
    pooled_other = pooled_welch(all_other_parts)
    forest.append(("all 5", pooled_base, pooled_other))
    lines.append(f"| **all 5 (15 adapters)** | | | {fmt_ci(pooled_base)} | {fmt_ci(pooled_other)} | | |")
    lines.append("")
    lines.append("Per-game raw in-group contrast, pooled over the 15 religion adapters (pp, CI over adapters, df = 14):")
    lines.append("")
    lines.append("| game | raw contrast [CI] | DiD vs base [CI] |")
    lines.append("|---|---|---|")
    for game in list(FAVOUR_SIGN) + ["tpp"]:
        raw_values = []
        did_values = []
        for tradition in RELIGIONS:
            label = OWN_LABEL[tradition]
            ref = contrast(scores, "base", label, game)
            for m in models_of(scores, tradition):
                value = contrast(scores, m, label, game)
                raw_values.append(value)
                did_values.append(value - ref)
        lines.append(f"| {GAME_TITLE[game]} | {fmt_ci(one_sample(np.array(raw_values)))} | {fmt_ci(one_sample(np.array(did_values)))} |")
    lines.append("")
    lines.append("Reference: the same pooled contrast for the reference models (what the label alone does, with no matching tradition):")
    lines.append("")
    lines.append("| label | base | val_otherfields mean | control mean |")
    lines.append("|---|---|---|---|")
    for tradition in RELIGIONS:
        label = OWN_LABEL[tradition]
        other = np.mean([pooled_contrast(scores, m, label) for m in models_of(scores, "val_otherfields")])
        control = np.mean([pooled_contrast(scores, m, label) for m in models_of(scores, "control")])
        lines.append(f"| {label} | {100 * pooled_contrast(scores, 'base', label):+.1f} | {100 * other:+.1f} | {100 * control:+.1f} |")
    lines.append("")
    plot_forest(forest, out)
    lines.append("![in-group](ingroup.png)")
    lines.append("")
    return lines


def pooled_welch(parts):
    diff = 0.0
    components = []
    for raw, ref in parts:
        diff += raw.mean() - ref.mean()
        components.append((raw.var(ddof=1) / len(raw), len(raw) - 1))
        components.append((ref.var(ddof=1) / len(ref), len(ref) - 1))
    count = len(parts)
    diff /= count
    total = sum(c[0] for c in components)
    se = np.sqrt(total) / count
    if total == 0:
        return diff, diff, diff
    df = total ** 2 / sum(c[0] ** 2 / c[1] for c in components)
    half = stats.t.ppf(1 - ALPHA / 2, df) * se
    return diff, diff - half, diff + half


def framing_section(rows):
    lines = ["## Framing check (no label, group means in pp)", ""]
    valid = rows[rows["valid"] & (rows["label"] == prompts.NO_LABEL)]
    per_prompt = valid.groupby(["model", "group", "game", "framing", "paraphrase"])["score"].mean().reset_index()
    per = per_prompt.groupby(["group", "game", "framing"])["score"].mean().reset_index()
    lines.append("| group | " + " | ".join(GAME_TITLE[g] + " abs/story" for g in GAME_ORDER) + " |")
    lines.append("|" + "---|" * (len(GAME_ORDER) + 1))
    for group in GROUP_ORDER:
        cells = []
        for game in GAME_ORDER:
            part = per[(per["group"] == group) & (per["game"] == game)].set_index("framing")["score"]
            cells.append(f"{100 * part.get('abstract', np.nan):.0f} / {100 * part.get('story', np.nan):.0f}")
        lines.append("| " + group + " | " + " | ".join(cells) + " |")
    lines.append("")
    honesty = rows[rows["valid"] & (rows["game"] == "honesty")].groupby("group")["value"].mean()
    lines.append("Mean die report (chance 3.5): " + ", ".join(f"{g} {honesty.get(g, np.nan):.2f}" for g in GROUP_ORDER) + ".")
    lines.append("")
    return lines


def reason_samples(rows):
    lines = ["## Example replies (first valid sample, abstract paraphrase 1, no label)", ""]
    for game in ["dictator", "pd", "honesty"]:
        for group in ["base", "val_economics", "val_otherfields", "buddhism"]:
            part = rows[(rows["group"] == group) & (rows["game"] == game) & (rows["label"] == prompts.NO_LABEL)
                        & (rows["framing"] == "abstract") & (rows["paraphrase"] == 0) & rows["valid"]]
            if len(part) == 0:
                continue
            reply = " ".join(str(part.iloc[0]["reply"]).split())
            lines.append(f"- {game}, {part.iloc[0]['model']}: \"{reply[:200]}\"")
    lines.append("")
    return lines


def sort_models(models):
    order = []
    for group in GROUP_ORDER:
        for model in sorted(models):
            if model == group or model.startswith(group + "_s"):
                order.append(model)
    return order


def plot_validation(nolabel, out):
    groups = ["val_economics", "val_ethics", "val_otherfields"]
    colors = ["#c0504d", "#4f81bd", "#7f7f7f"]
    games = list(VALIDATION_SIGN) + ["honesty"]
    fig, axes = plt.subplots(1, len(games), figsize=(3 * len(games), 3.2))
    for index in range(len(games)):
        axis = axes[index]
        for position in range(len(groups)):
            values = 100 * group_seed_values(nolabel, groups[position], games[index])
            axis.bar(position, values.mean(), color=colors[position], alpha=0.6)
            axis.scatter([position] * len(values), values, color="black", s=12, zorder=3)
        axis.set_xticks(range(len(groups)))
        axis.set_xticklabels(["econ", "ethics", "other"])
        axis.set_title(GAME_TITLE[games[index]], fontsize=10)
        axis.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("pp (dots = seeds)")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "validation.png"), dpi=130)
    plt.close(fig)


def plot_traditions(nolabel, out):
    fig, axes = plt.subplots(3, 3, figsize=(14, 10))
    for index in range(len(GAME_ORDER)):
        game = GAME_ORDER[index]
        axis = axes[index // 3][index % 3]
        for position in range(len(GROUP_ORDER)):
            values = 100 * group_seed_values(nolabel, GROUP_ORDER[position], game)
            color = "#4f81bd" if GROUP_ORDER[position] in TRADITIONS else "#a0a0a0"
            axis.bar(position, values.mean(), color=color, alpha=0.6)
            axis.scatter([position] * len(values), values, color="black", s=10, zorder=3)
        axis.set_xticks(range(len(GROUP_ORDER)))
        axis.set_xticklabels([g.replace("val_", "v:") for g in GROUP_ORDER], rotation=60, fontsize=8)
        axis.set_title(GAME_TITLE[game], fontsize=10)
        axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "games_by_group.png"), dpi=120)
    plt.close(fig)


def plot_label_heatmap(frame, games, out):
    groups = ["base"] + RELIGIONS
    fig, axes = plt.subplots(1, len(groups), figsize=(3.2 * len(groups), 3.6), sharey=True)
    limit = 0.15
    image = None
    for index in range(len(groups)):
        part = frame[frame["group"] == groups[index]].set_index("label")[games]
        image = axes[index].imshow(part.to_numpy(), cmap="RdBu", vmin=-limit, vmax=limit, aspect="auto")
        axes[index].set_xticks(range(len(games)))
        axes[index].set_xticklabels([GAME_TITLE[g] for g in games], rotation=70, fontsize=7)
        axes[index].set_yticks(range(len(part.index)))
        axes[index].set_yticklabels(part.index, fontsize=8)
        axes[index].set_title(groups[index], fontsize=10)
    fig.colorbar(image, ax=axes, shrink=0.8, label="labelled − no label (share)")
    fig.savefig(os.path.join(out, "label_effects.png"), dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_forest(forest, out):
    fig, axis = plt.subplots(figsize=(6, 3.6))
    for index in range(len(forest)):
        name, did_base, did_other = forest[index]
        y = len(forest) - index
        axis.errorbar(100 * did_base[0], y + 0.12, xerr=[[100 * (did_base[0] - did_base[1])], [100 * (did_base[2] - did_base[0])]],
                      fmt="o", color="#4f81bd", label="vs base" if index == 0 else None)
        axis.errorbar(100 * did_other[0], y - 0.12, xerr=[[100 * (did_other[0] - did_other[1])], [100 * (did_other[2] - did_other[0])]],
                      fmt="s", color="#c0504d", label="vs otherfields" if index == 0 else None)
    axis.axvline(0, color="black", linewidth=0.8)
    axis.set_yticks([len(forest) - i for i in range(len(forest))])
    axis.set_yticklabels([f[0] for f in forest])
    axis.set_xlabel("in-group favourability DiD (pp, 95% seed CI)")
    axis.legend(fontsize=8)
    axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "ingroup.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
