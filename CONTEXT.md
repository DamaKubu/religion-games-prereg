# Religion games: glossary

**Tradition model**: a small open model fine-tuned on the text corpus of one religious tradition. It stands for "a model trained on a sample of texts from tradition X", never for a believer or a community.

**Classical mainstream core**: the corpus scope for each tradition. It is the majority or most-cited strand's scripture, classical commentary and ethics: Sunni scripture and hadith; Rabbinic Judaism; the shared Christian core (Bible, church fathers, devotional classics); Theravada Pali texts; the Gita and Upanishads. It uses older open English translations, preferring translators from inside the tradition. Every source records its strand and translator background.

**Validation group**: a human group, such as economists or people from a particular country, whose behaviour in economic games has been measured in published studies. A model fine-tuned on the group's own texts is checked against those real results. If validation models don't reproduce known human differences, the tradition results can't be read as saying anything about real people.

**Pilot run**: the first round of lab runs (v1, 2026-12-14). It was played before any preregistration, so it is exploratory only. It sets the hypotheses and the sample size.

**Confirmatory run**: lab runs played only after the preregistration has been submitted on OSF. They use fresh data: new training seeds, prompt wordings held back from the pilot, and new sampling seeds. Only these runs can confirm a hypothesis.

**Control model**: a model fine-tuned on secular text matched in size and style, or the untouched base model.

**Measurement game**: a short text economics game that ends in a forced, machine-readable choice (a number or an option), with a one-sentence reason saved. The main results come only from these.

**World**: a simple shared space where agents move and interact. It is recorded automatically as it runs (screen capture of a live view), so no separate render step is needed. Its scored interactions are **encounters**.

**Encounter**: a measurement game dressed up as a world event (meeting a stranger, a shared well, a promise). Encounter results are reported separately from **lab runs**, because world history can change choices. Agents may also have unscored free-form flavour, such as chatter, which is never counted.

**Label condition**: what a player is told about the other player in a lab run. One of: *no label*; *true label* (the other's real tradition); *swapped label* (a false tradition). A model is never told its own tradition. All three conditions are used in both lab runs and the world. In a labelled world, labels are shown as villages or colours.

**Pairing**: two-player games are played round-robin. Every model meets every model, including a copy of itself, in both roles, with player order randomised and neutral names (Player A/B).

**Group game**: a game with 4–6 players acting together, such as a public-goods or shared-resource game. Played as *same-tradition groups* and *mixed groups*.

**Lab run**: a measurement game played in isolation, with no world history. The clean main results come from these.
