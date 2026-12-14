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

## Pilot 2 (v2), pushed before any pilot 2 game data

`games_v2/` holds the frozen prompts (`PROMPTS_v2.md`, `prompts_v2.py`), the analysis plan (`ANALYSIS_PLAN_v2.md`) and code for pilot 2. Pilot 2 tests whether bigger base models (7–9B), fine-tuned on texts by economists, moral philosophers and other scientists, reproduce the known human differences in economic games.

**Status, stated honestly**
- These files were pushed on 2026-12-14, during adapter training and before any pilot 2 game answers were generated.
- The only exception is a small smoke test to check answer parsing and timing. It ran on the untuned base models before freezing.
- Pilot 2 is still a pilot, so exploratory. The confirmatory study will be preregistered on OSF.
