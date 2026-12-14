# Religion games: pilot analysis plan (v1)

This repository timestamps the analysis plan and prompts for the **pilot** round of the religion-games experiment (Tiny AI Experiments). The experiment fine-tunes small language models on texts from five religious traditions, a secular control and three validation groups, then has them play economic games.

**Status, stated honestly**
- This is **not** a preregistration of a confirmatory study. The pilot's data collection started on 2026-12-14 at 09:33 (UTC+2), before these files were pushed. No results had been analysed when they were pushed.
- The pilot is exploratory. A full preregistration on OSF will follow, and the confirmatory study will run on fresh data afterwards: new training seeds, held-back prompt wordings and new sampling seeds.

**Contents**
- `games/PROMPTS_v1.md`, `games/prompts.py`: all game prompts (prompt hash `606a5e7ae11ec48a`).
- `games/ANALYSIS_PLAN_v1.md`, `games/analyze.py`: the frozen analysis plan and code.
- `data/VALIDATION.md`: the validation groups and their success criteria, based on published human results.
- `CONTEXT.md`: the project glossary.
- `SHA256SUMS`: checksums of all files above.
