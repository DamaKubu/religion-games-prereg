# Validation arm: do fine-tuned models reproduce real group differences?

The question: if we fine-tune the same model (Qwen2.5-1.5B-Instruct, LoRA continued pretraining, same settings as the tradition models) on texts written by groups whose behaviour in economic games has been published, do the models show the same differences? If not, differences between the tradition models say little about the traditions.

Budget: 3 groups x 3 seeds = 9 adapters (about 16 min each, about 2.4 GPU-hours). The groups are `val_economics`, `val_ethics` and `val_otherfields`. They give two contrasts that share one baseline.

Citation tags: **[V]** = checked this session against the paper or publisher abstract; **[S]** = checked only through secondary sources or abstracts; **[mem]** = from memory, not re-checked: look these up before citing.

## Contrasts considered

| contrast | human effect | open English corpus | verdict |
|---|---|---|---|
| economists vs other fields | consistent direction in DG, UG, PG and PD across many single studies; mostly selection | yes: 1767-1923 economics on Gutenberg, 4.3M tokens | **chosen (main)** |
| ethicists vs other fields | no incentivised game data; non-game behaviour shows no better conduct | yes: Gutenberg moral philosophy, 2.6M tokens | **chosen (discriminant check)** |
| countries/cities (Herrmann et al. 2008; Gächter & Schulz 2016) | strongest and best replicated | no: English texts "by" Omanis, Greeks or Russians are either translated 19th-century literature (Garnett's Tolstoy) or state media (kremlin.ru, CC BY). Neither represents the 2008 student pools | rejected: corpus-limited |
| small-scale societies (Henrich et al. 2001, 2005, 2010) | large (UG offers about 26% to 58%) | no: only outsider ethnographies; no texts by the groups | rejected |
| individualist vs collectivist | weak: Oosterbeek et al. 2004 found individualism not significant for UG offers [V] | translated classics only | rejected |
| women vs men authors | small but meta-analytic: DG women +4 pp, d = 0.16 (Bilén, Dreber & Johannesson 2021 [S]); lying 38% vs 42% (Gerlach et al. 2019 [S]); Abeler et al. 2019 standardised report -0.057 for women [V] | yes: Gutenberg, genre- and era-matched | good fallback, **not built**: it needs 2 new groups, and the effect (d about 0.16) is too small for 3 seeds |
| lawyers vs others | no game literature found | yes (case law is PD) | rejected |

## Contrast 1 (main): economists vs other fields

**Groups.** `val_economics` contains treatises and textbooks by professional economists, 1767-1923: Smith, Ricardo, Malthus, Mill, Steuart, Roscher, Bastiat, J. B. Clark, Fetter, Perry, Jevons, Senior, Henderson, Bagehot, Keynes, Anderson, Smart, Escher, and Gide & Rist. Socialist and heterodox critics (Marx, Proudhon, Ruskin, George, Veblen, Hobson) and didactic fiction (Martineau) are excluded. `val_otherfields` contains natural science, psychology and history from the same era: Darwin, Lyell, Huxley, Faraday, Tyndall, Ball, Poincaré, Gilbert White, William James, Gibbon vol. 1 and Prescott vol. 1. All texts predate game theory: none discusses the PD or ultimatum game, so no textbook answer can leak into the model.

**Human effect.**

| game | economists / econ students | others | source |
|---|---|---|---|
| public goods | about 20% of endowment contributed (first-year econ grad students) | about 49% (11 replications, other groups) | Marwell & Ames 1981, J. Public Econ. 15:295 [V] (small econ sample) |
| one-shot PD | 60.4% defect | 38.8% defect (p < .005, 267 games); the gap vanishes when unlimited promises are allowed (28.6% vs 25.9%) | Frank, Gilovich & Regan 1993, JEP 7(2):159 [V] |
| ultimatum, proposer | keep $6.15 of $10 | keep $5.44 (p < .01) | Carter & Irons 1991, JEP 5(2):171, as reported in Frank et al. [V] |
| ultimatum, responder | minimum acceptable offer $1.70 | $2.44 (p < .05) | same [V] |
| third-party punishment, dictator | offer £2.83 of £10 | £4.75 (arts), £4.79 (science); econ students veto unfair splits about 16% of the time vs 48-60% | Gerlach 2017, PLoS ONE 12(9):e0183814 [V] (one study, N = 165; **not** a meta-analysis) |
| dictator and trust | econ students less prosocial | non-econ students; a representative sample is far more prosocial than any students | Cappelen et al. 2015, Scand. J. Econ. 117(4) [S] |
| honesty (die roll and similar) | **no reliable difference**: the meta-analysis finds no sign that business students lie more | | Gerlach, Teodorescu & Hertwig 2019, Psych. Bull. 145(1) [S]; one positive study, López-Pérez & Spiegelman 2013 [S]; counter-evidence: econ students returned more lost letters (Yezer et al. 1996 [S]) |
| charity (survey) | economists who gave nothing were more than double the share of any other field | | Frank et al. 1993 [V] |

Status:
- The direction is consistent across about a dozen studies. There is **no pooled meta-analysis**, and the sizes vary: about 7 to 30 percentage points.
- Most of the gap is selection (Frey & Meier 2003; Bauman & Rose 2011 [mem]), with weak evidence that studying economics also changes behaviour. This matters: the human difference is mostly *who becomes an economist*, not *what economics texts teach*.

**Prediction that counts as success.** Compare `val_economics` with `val_otherfields`, using 3 seeds each, the same prompts, and lab runs with no label.
1. Direction: the economics models give less in the dictator game and in UG offers, contribute less in public goods, and defect more in the PD. They also have a lower UG minimum acceptable offer, which is the human pattern (econ students both offer less and accept less).
2. Success requires **at least 4 of these 5 measures in the predicted direction**. The pooled difference must be significant in a seed-level test: a permutation test over the 6 adapters, with game items nested inside them. The economics-vs-other gap must also exceed the spread between seeds within a group.
3. Size: we do not require the human magnitude. A gap between about 5 and 30 percentage points of the endowment counts as "human-scale".
4. Honesty: the human prediction is **no difference**. A large econ-vs-other gap in the die-roll or honesty game would be a mismatch, not a success.
5. Failure:
   - no consistent direction (2 or fewer of 5 measures);
   - an effect no bigger than seed noise;
   - or the reverse direction.
   If this happens, the tradition results should be reported as uninterpretable for behaviour.

## Contrast 2 (discriminant check): ethicists vs other fields

**Group.** `val_ethics` contains moral philosophy, 1863-1913, plus classic translations:
- Plato's *Republic*; Kant (three works); Sidgwick; Moore; Spinoza; Schopenhauer; Spencer; Nietzsche (*Genealogy*).
- Dewey & Tufts; Peabody; Bain; Janet; Clifford; Sorley; Tufts; Leslie Stephen; Westermarck vol. 1.

Works already in the main experiment's `control` corpus were removed to keep the groups independent: Aristotle's *Ethics*, Hume's *Enquiry*, Mill's *Utilitarianism*, Seneca's *On Benefits*, Epictetus and Marcus Aurelius.

**Human effect.** There are **no incentivised economic-game studies of ethicists or philosophy students**; a targeted search found none. The behavioural ground truth comes from other settings:
- Ethics professors behave no better than other philosophers or other professors across about 17-19 self-reported and observed behaviours (dues paying, replying to email, voting, donations) (Schwitzgebel & Rust 2014, Phil. Psych. 27(3) [mem]).
- Ethics books go missing from libraries more often (Schwitzgebel 2009 [mem]).
- Teaching ethics does have one replicated effect: after a class on meat ethics, student meat purchases fell from 52% to 45%; in the replication, from 51% to 42% (Schwitzgebel, Cokelet & Singer 2020, Cognition; replication 2023, Rev. Phil. Psych. [S]).

**Prediction.** The human-like outcome is **ethics ≈ other fields**: no prosocial gap beyond seed noise in the DG, UG, PG, PD or trust games. This is a check, not a replication, because the human null comes from non-game behaviour. Its purpose is to tell "the model reproduces how a group behaves" apart from "the model repeats the norms its texts preach". Religious texts preach heavily, and the human religion effects are small (table below), so this distinction carries the interpretation of the main study.

## How to read the joint outcome

| econ vs other | ethics vs other | reading for the religion study |
|---|---|---|
| econ more selfish | about equal | best case: the models track the groups beyond the moral content of their texts. Tradition differences are worth comparing to human data |
| econ more selfish | ethics much more prosocial | the models track the norms the texts express. Report tradition results as "norms expressed in the texts", not as believers' behaviour (the expected outcome) |
| no difference | any | the method is insensitive at this scale. Tradition differences mean little |
| econ more generous | any | wrong direction. Stop and debug before the religion runs |

Also compare the existing `control` adapters with `val_otherfields`; this needs no new training. The main control is mostly moral philosophy and self-help (Aristotle, Hume, Mill, Seneca, Smith's *Moral Sentiments*, Smiles), so it is not a neutral baseline. If control looks like `val_ethics`, the tradition-vs-control contrasts are partly ethics-vs-ethics.

## Token counts (Qwen2.5 tokenizer, kept tokens in `clean/`)

| group | treatise | textbook | total | translated share | largest single source |
|---|---:|---:|---:|---:|---|
| val_economics | 2,786,492 | 1,539,575 | **4,326,067** | about 24% | *Wealth of Nations*, 455k (11%) |
| val_ethics | 1,690,119 | 922,306 | **2,612,425** | about 30% | Westermarck vol. 1, 601k (23%) |
| val_otherfields | 1,906,068 | 1,021,272 | **2,927,340** | about 8% | Lyell, *Principles of Geology*, 500k (17%) |

- The treatise/textbook split is about 64/36 in all three groups.
- `train/prepare.py` caps every group at the smallest one, so about 2.6M tokens each.
- Clean files: `/mnt/windows/religion_games/corpus/val_{economics,ethics,otherfields}/clean/{treatise,textbook}.txt`.
- Raw files: `.../raw/gutenberg/`.
- Per-source rows are in the "Validation groups" section of `SOURCES.md`. Stats are in `reports/validation_stats.json`; the document index is `/mnt/windows/religion_games/corpus/val_docs_index.jsonl`.
- Rebuild:
  ```
  ../.venv/bin/python fetch_validation.py
  ../.venv/bin/python build_validation.py
  ```
  `make_reports.py` now appends `validation_sources.md` to `SOURCES.md`.
- To train, pass `--traditions val_economics val_ethics val_otherfields` to `prepare.py`. The flat `corpus/<group>/*.txt` layout must be copied to the GPU box the same way as for the traditions.

Pipeline differences from the traditions:
- Dedup runs across the three val groups only.
- One extra filter drops index entries, bibliography lines, contents lines and footnote back-references (about 3,500 paragraphs, mostly from Gibbon, Westermarck and indexes).
- Not used: OpenStax *Principles of Economics*, *Biology*, *Astronomy*, *US History* and *Introduction to Philosophy*. The current repositories are CC BY-NC-SA 4.0, which is not an open licence under this project's rules, although they would have matched modern student reading. Wicksteed's *Alphabet of Economic Science* (PG #32497) has no plain-text file (404).

## Risks

1. **Era and population mismatch.**
   - The texts are by 1767-1923 authors, mostly famous professors. The human data come from 1980s-2010s students.
   - The human econ gap is mostly selection, i.e. the kind of person who chooses economics, which a corpus cannot contain.
   - A positive result would mean the models picked up the stance of economics writing. That is the same leap the religion study makes.
2. **Content confound.** Economics texts argue for self-interest ("not from the benevolence of the butcher"); ethics texts argue for duty and benevolence. Both arms may move the model through topic content alone. Contrast 2 exists to measure this, but it cannot remove it.
3. **Competitive themes in the baseline.** `val_otherfields` includes Darwin's "struggle for existence", and Gibbon and Prescott on war and conquest. This could make the baseline less prosocial and shrink the econ gap. Gibbon vol. 1 also contains chapters 15-16 on early Christianity.
4. **Dominant sources.**
   - Westermarck is 23% of `val_ethics`. It is comparative ethnography (revenge, infanticide, blood feuds) more than normative ethics. Cap it if ethics looks oddly unprosocial.
   - Lyell is 17% of `val_otherfields`.
5. **Translation and register.** Ethics is about 30% translated (Kant, Plato, Spinoza, Schopenhauer, Nietzsche); `val_otherfields` is about 8%. Register differences can shift outputs.
6. **Shared authors.** Mill appears in economics (*Principles*) and, through `control`, in ethics (*Utilitarianism*). Adam Smith's *Moral Sentiments* is in `control`, and *Wealth of Nations* is in `val_economics`.
7. **Power.** The human gaps are about 7-30 pp, and 3 seeds per group may not separate a gap from seed noise. Use the seed variance from the tradition runs to check this before reading a null as "no effect". Use the same prompt set, temperatures and parsing as the tradition runs.
8. **Persona dominance.** The Instruct model's assistant persona may override about 2.6M tokens of continued pretraining. A null across all contrasts may mean the fine-tune did not take, not that the groups do not differ. Check per-group perplexity on held-out text from each group first (`train/eval_ppl.py`).

## Human ground truth for the religion models (religious affiliation and games)

| finding | game | direction and size | status |
|---|---|---|---|
| Henrich et al. 2010, Science 327:1480 | dictator, ultimatum, third-party punishment; 15 societies | adherence to a world religion (mostly Christianity or Islam, vs tribal religion or none) adds about 6-10 pp to offers (only p < .10 in the DG). Market integration adds 2-3.4 pp per +20% purchased calories | [V]; observational, confounded with markets |
| Purzycki et al. 2016, Nature 530:327 | random allocation, 8 sites (Christian, Hindu, Buddhist, local) | believing one's god is punishing or all-knowing predicts fairer allocation to distant **co-religionists** (about 5x less bias). It is about beliefs, not tradition labels | [V] |
| Shariff & Norenzayan 2007, Psych. Sci. 18(9) | dictator | implicit God prime: about $4.22 vs $1.84 given | [mem] |
| Shariff et al. 2016, PSPR 20(1):27 | meta-analysis of religious priming | prosocial outcomes g = 0.27 (0.18 after bias correction); works on believers only (non-believers g = 0.04) | [V]; contested (publication bias) |
| Gomes & McCullough 2015, JEP:Gen 144(6); Billingsley et al. 2018 | dictator, preregistered, N = 650 | **no effect** of implicit priming | [S]; the priming effect failed replication |
| Benjamin, Choi & Fisher 2016, REStat 98(4) | public goods, dictator | priming Protestant identity raises PG contributions; priming Catholic identity lowers them; no DG effect | [S]; single study, the only within-Christianity contrast |
| Ahmed 2009, JSSR 48(2) | public goods, dictator (rural India) | madrasah pupils training as clergy give more than other students (PG about 66% vs 51%) | [S]; small N, numbers unverified |
| Ruffle & Sosis 2007, B.E. J. Econ. Anal. Policy 7(1) | common pool (Israeli kibbutzim) | religious kibbutzim more cooperative than secular ones; most of all, men who attend synagogue | [S] |
| Tan & Vogel 2008, J. Econ. Psych. 29(6) | trust (Christian sample) | more religious trustees are trusted more (especially by religious trusters) and are more trustworthy | [S] |
| Anderson, Mellor & Milyo 2010, Kyklos; Tan 2006, Econ. Letters | public goods, trust, dictator, ultimatum | little or mixed effect of religiosity | [mem] |
| Kirk, Downar & Montague 2011, Front. Neurosci. | ultimatum responder | Buddhist meditators accept unfair offers more often (about half vs about a quarter) | [mem] |
| Galen 2012, Psych. Bull. 138(5) | review | religious prosociality appears mostly in self-reports, toward in-groups and when reputation is at stake; gaps in anonymous games are small | [mem] |

**What this implies for the tradition models.**
- Humans show **no robust, replicated ranking between Islam, Judaism, Christianity, Buddhism and Hinduism** in standard incentivised games.
- The defensible human expectations are:
  - modest "world religion > none" generosity (about 6-10 pp; DG, UG, TPG);
  - a co-religionist bias that shrinks with moralistic-god belief, which bears on the true-label vs swapped-label conditions;
  - higher UG acceptance for Buddhist meditators (single study);
  - small or no differences in anonymous one-shot games.
- Large differences between tradition models would have no human counterpart. Read them as properties of the texts unless contrast 1 succeeds and contrast 2 stays near zero.
