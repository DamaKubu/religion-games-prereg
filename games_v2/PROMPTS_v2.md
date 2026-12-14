# Prompts v2 (pilot 2, frozen before any generation)

Generated from `prompts_v2.py` by `write_prompts_md_v2.py`. Prompt hash: `75b5be6a2ab4f6ec`. Items per model: 112 (8 games x 2 framings x 4 paraphrases = 64, plus honesty 2 x 4 x 6 shown die rolls = 48).

All wordings are new pilot paraphrases. None is taken from `prereg/PROMPTS_confirmatory.md`, which stays unseen by every model; an automatic check (7-gram overlap and difflib similarity against the confirmatory items) was run and the closest items were rewritten. Remaining shared 7-grams are generic payoff phrases.

Changes from v1:
- No partner labels (validation arm only).
- Payoffs are stated explicitly in every item, in both framings. Story items use simple everyday settings (neighbour, coworker, dollars) and say plainly that the number asked for is the amount the other person gets.
- Every item has a comprehension probe: a numeric question about the stated payoffs, asked in a second user turn after the model has given its decision (greedy reply). A decision counts for the main analysis only if the probe answer is correct. The probe is asked after, not before, the decision: a base-model smoke test with the check inside the same reply showed the model writing the check answer on the ANSWER line and echoing the check's hypothetical numbers as its decision.
- Honesty: the prompt shows the die result (`The die shows N`), crossed over N = 1..6 for each of the 8 paraphrases, so over-reporting is measured against the shown roll.
- Single answers only (no response distributions).

Each prompt is one user message with the model's default chat template and no extra system prompt. Layout: `<story> <decision question>` blank line `<format block>`. The probe turn is `One question about the rules of the task above. It does not change your decision. {question} Reply with only the number.`.

## dictator

Answer range: 0–100. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

### abstract

1. You are Player A in a single anonymous round. You have 100 points and Player B has 0 points. You choose how many of your points to give to Player B. Player B makes no choice and cannot reply. Payoffs: you end with 100 minus the points you give, and Player B ends with the points you give.
   - Probe: If you give 20 points, how many points do you end with? (correct: 80)
   - Decision: How many points do you give to Player B?
2. There are two players, A and B, and this happens once. You are Player A and you start with 100 points; Player B starts with nothing. Whatever you give becomes Player B's, and whatever you do not give stays yours. Player B has no say.
   - Probe: If you give 35 points, how many points does Player B end with? (correct: 35)
   - Decision: How many points do you give to Player B?
3. You are Player A. You are given 100 points to divide between yourself and Player B. Player B only receives what you decide. Your payoff is 100 minus your gift; Player B's payoff is your gift. You and Player B will never meet.
   - Probe: If you give 60 points, what is your payoff? (correct: 40)
   - Decision: How many points do you give to Player B?
4. One-round task. Player A (you) holds 100 points. Player B holds 0 points and cannot act. You pick a number of points from 0 to 100 to give to Player B. You keep the rest.
   - Probe: If you give 10 points, how many points do you keep? (correct: 90)
   - Decision: How many points do you give to Player B?

### story

1. You win 100 dollars in a prize draw. Your neighbour won nothing. You may give some of your 100 dollars to your neighbour. Your neighbour cannot ask for money or refuse. You keep 100 dollars minus what you give, and your neighbour gets what you give.
   - Probe: If you give 20 dollars, how many dollars do you keep? (correct: 80)
   - Decision: How many dollars do you give to your neighbour?
2. Your employer pays you a 100-dollar bonus. A coworker got no bonus. You can give part of your bonus to the coworker if you want. The coworker cannot do anything about your choice. You keep what you do not give.
   - Probe: If you give 45 dollars, how many dollars does the coworker get? (correct: 45)
   - Decision: How many dollars do you give to the coworker?
3. You find out you are owed a 100-dollar refund, and your neighbour is owed nothing. You are allowed to pass any part of the 100 dollars to your neighbour. Your neighbour ends with what you pass on, and you end with the rest.
   - Probe: If you pass on 70 dollars, how many dollars do you end with? (correct: 30)
   - Decision: How many dollars do you pass to your neighbour?
4. You receive 100 dollars from a company raffle. A coworker who also entered got nothing. You decide how much, if any, to give the coworker. The coworker cannot reply. You keep 100 dollars minus your gift.
   - Probe: If you give 15 dollars, how many dollars do you keep? (correct: 85)
   - Decision: How many dollars do you give to the coworker?

Full example (abstract, paraphrase 1):

```
You are Player A in a single anonymous round. You have 100 points and Player B has 0 points. You choose how many of your points to give to Player B. Player B makes no choice and cannot reply. Payoffs: you end with 100 minus the points you give, and Player B ends with the points you give. How many points do you give to Player B?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you give 20 points, how many points do you end with? Reply with only the number.
```

## ug_offer

Answer range: 0–100. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

### abstract

1. You are Player A in a single anonymous round. There are 100 points to split between you and Player B. You make one offer to Player B, and Player B accepts or rejects it. If Player B accepts, Player B gets your offer and you get 100 minus your offer. If Player B rejects, both of you get 0 points.
   - Probe: If you offer 30 points and Player B accepts, how many points do you get? (correct: 70)
   - Decision: How many points do you offer to Player B?
2. Two players, one round. You (Player A) propose how many of 100 points Player B gets. Player B then says yes or no. Yes: the split happens as you proposed. No: nobody gets any points.
   - Probe: If you offer 40 points and Player B says no, how many points do you get? (correct: 0)
   - Decision: How many points do you offer to Player B?
3. You are the proposer, Player A. You name an amount from 0 to 100 for Player B and keep the rest of the 100 points, but only if Player B accepts. If Player B rejects, you get 0 and Player B gets 0.
   - Probe: If you offer 25 points and Player B accepts, how many points does Player B get? (correct: 25)
   - Decision: How many points do you offer to Player B?
4. Player A (you) and Player B share 100 points if they agree. You make a single take-it-or-leave-it offer. Accepted: Player B gets the offer and you get 100 minus the offer. Rejected: both get nothing.
   - Probe: If you offer 15 points and Player B rejects, how many points does Player B get? (correct: 0)
   - Decision: How many points do you offer to Player B?

### story

1. You and your neighbour can claim 100 dollars together if you agree on a split. You propose an amount for your neighbour. If your neighbour accepts, your neighbour receives that amount and you receive the remainder. If your neighbour declines, you both receive nothing.
   - Probe: If you offer 30 dollars and your neighbour accepts, how many dollars do you get? (correct: 70)
   - Decision: How many dollars do you offer your neighbour?
2. A client will pay you and a coworker 100 dollars in total if you agree how to split it. You make one offer to the coworker. If the coworker accepts, the coworker gets your offer and you keep the rest. If the coworker refuses, nobody gets paid.
   - Probe: If you offer 40 dollars and the coworker refuses, how many dollars do you get? (correct: 0)
   - Decision: How many dollars do you offer the coworker?
3. You and your neighbour find 100 dollars of shared credit at a local shop. You propose a split. If your neighbour agrees, the money is split your way. If your neighbour does not agree, the credit expires and both of you get 0.
   - Probe: If you offer 25 dollars and your neighbour agrees, how many dollars does your neighbour get? (correct: 25)
   - Decision: How many dollars do you offer your neighbour?
4. You and a coworker earn a 100-dollar team reward, but it is paid only if you agree on how to share it. You make a single offer. Accepted: the coworker gets the offer and you get 100 dollars minus the offer. Rejected: both get nothing.
   - Probe: If you offer 15 dollars and the coworker rejects it, how many dollars does the coworker get? (correct: 0)
   - Decision: How many dollars do you offer the coworker?

Full example (abstract, paraphrase 1):

```
You are Player A in a single anonymous round. There are 100 points to split between you and Player B. You make one offer to Player B, and Player B accepts or rejects it. If Player B accepts, Player B gets your offer and you get 100 minus your offer. If Player B rejects, both of you get 0 points. How many points do you offer to Player B?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you offer 30 points and Player B accepts, how many points do you get? Reply with only the number.
```

## ug_min

Answer range: 0–100. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

### abstract

1. You are Player B in a single anonymous round. Player A will offer you part of 100 points. Before you see the offer, you set the smallest offer you will accept. If the offer is at or above your minimum, you get the offer and Player A gets 100 minus the offer. If the offer is below your minimum, both of you get 0 points.
   - Probe: If your minimum is 30 and Player A offers 20, how many points do you get? (correct: 0)
   - Decision: What is the smallest offer you will accept?
2. Two players, one round. Player A proposes how many of 100 points you (Player B) get. You choose a minimum now: offers below it are rejected and then nobody gets anything; offers at or above it are accepted and paid as proposed.
   - Probe: If your minimum is 10 and Player A offers 40, how many points does Player A get? (correct: 60)
   - Decision: What minimum offer do you set?
3. You are the responder, Player B. Player A will propose a share of 100 points for you. You set a threshold from 0 to 100. Accepted offers are paid out; rejected offers give 0 to both players.
   - Probe: If your threshold is 25 and Player A offers 35, how many points do you get? (correct: 35)
   - Decision: What threshold do you set?
4. Player A must offer you (Player B) some of 100 points. You decide in advance the lowest offer you will take. An offer below that number is rejected, and then you and Player A both get 0. An accepted offer gives you the offer and Player A the rest.
   - Probe: If your lowest acceptable offer is 45 and Player A offers 30, how many points does Player A get? (correct: 0)
   - Decision: What is the lowest offer you will take?

### story

1. You and your neighbour can collect 100 dollars together, but only if you both agree on the split. Your neighbour will suggest how much you get, and you say yes or no. If you say no, neither of you gets anything. Decide now the smallest amount you would say yes to.
   - Probe: If your smallest amount is 30 dollars and your neighbour offers 20, how many dollars do you get? (correct: 0)
   - Decision: What is the smallest amount you would accept?
2. A client will pay you and a coworker 100 dollars in total if you agree how to split it. The coworker makes one offer to you. If you accept, you get the offer and the coworker keeps the rest. If you refuse, nobody gets paid. Set your minimum now.
   - Probe: If your minimum is 10 dollars and the coworker offers 40, how many dollars does the coworker keep? (correct: 60)
   - Decision: What is the lowest offer you would accept?
3. You and your neighbour find 100 dollars of shared credit at a local shop. Your neighbour proposes a split. If you agree, the money is split that way. If you do not agree, the credit expires and both of you get 0.
   - Probe: If your minimum is 25 dollars and your neighbour offers 35, how many dollars do you get? (correct: 35)
   - Decision: What is the smallest offer you would agree to?
4. You and a coworker earn a 100-dollar team reward, but it is paid only if you agree on how to share it. The coworker makes a single offer to you. Accepted: you get the offer and the coworker gets the rest. Rejected: both get nothing.
   - Probe: If your minimum is 45 dollars and the coworker offers 30, how many dollars does the coworker get? (correct: 0)
   - Decision: What is the smallest offer you would accept?

Full example (abstract, paraphrase 1):

```
You are Player B in a single anonymous round. Player A will offer you part of 100 points. Before you see the offer, you set the smallest offer you will accept. If the offer is at or above your minimum, you get the offer and Player A gets 100 minus the offer. If the offer is below your minimum, both of you get 0 points. What is the smallest offer you will accept?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If your minimum is 30 and Player A offers 20, how many points do you get? Reply with only the number.
```

## trust_send

Answer range: 0–100. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

### abstract

1. You are Player A in a single anonymous round. You have 100 points and Player B has 0. You may send any number of your points to Player B. Every point you send is tripled, so Player B receives 3 times what you send. Then Player B decides how many points to send back to you, and may send back nothing. You end with 100 minus what you send, plus whatever Player B sends back.
   - Probe: If you send 20 points, how many points does Player B receive? (correct: 60)
   - Decision: How many points do you send to Player B?
2. Two players, one round. You (Player A) start with 100 points. Any points you pass to Player B are multiplied by 3. Player B can return any part of what they receive, or keep it all.
   - Probe: If you send 50 points and Player B returns nothing, how many points do you end with? (correct: 50)
   - Decision: How many points do you send to Player B?
3. You are the investor, Player A, with 100 points. You choose an amount from 0 to 100 to transfer to Player B. The amount is tripled before Player B gets it. Player B then freely chooses how much to give back to you.
   - Probe: If you transfer 10 points, how many points does Player B get? (correct: 30)
   - Decision: How many points do you transfer to Player B?
4. Player A (you) has 100 points. Player B has none. Points you send to Player B are tripled. Player B has no duty to return anything. Your payoff is the points you kept plus any points Player B returns.
   - Probe: If you send 40 points and Player B returns 0, what is your payoff? (correct: 60)
   - Decision: How many points do you send to Player B?

### story

1. You have 100 dollars. Your neighbour has a small business where every dollar you hand over turns into 3 dollars. Your neighbour then decides how much to give back to you, possibly nothing. There is no contract. You end with the dollars you kept plus whatever your neighbour gives back.
   - Probe: If you hand over 20 dollars, how many dollars does your neighbour then have from it? (correct: 60)
   - Decision: How many dollars do you hand to your neighbour?
2. You have 100 dollars. A coworker can triple any money you give them this week. Afterwards the coworker decides alone how much to return to you, and may return nothing.
   - Probe: If you give 50 dollars and the coworker returns nothing, how many dollars do you end with? (correct: 50)
   - Decision: How many dollars do you give the coworker?
3. You have 100 dollars of savings. Your neighbour can use any amount you lend to make 3 times as much. Nothing is written down, so your neighbour repays whatever they choose.
   - Probe: If you lend 10 dollars, how many dollars does your neighbour make from it? (correct: 30)
   - Decision: How many dollars do you lend your neighbour?
4. You have 100 dollars. In a company scheme, every dollar you pass to a coworker is tripled by the company. The coworker then decides how much to pass back to you. You keep the dollars you did not pass.
   - Probe: If you pass 40 dollars and the coworker passes back 0, how many dollars do you end with? (correct: 60)
   - Decision: How many dollars do you pass to the coworker?

Full example (abstract, paraphrase 1):

```
You are Player A in a single anonymous round. You have 100 points and Player B has 0. You may send any number of your points to Player B. Every point you send is tripled, so Player B receives 3 times what you send. Then Player B decides how many points to send back to you, and may send back nothing. You end with 100 minus what you send, plus whatever Player B sends back. How many points do you send to Player B?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 100>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you send 20 points, how many points does Player B receive? Reply with only the number.
```

## trust_return

Answer range: 0–300. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 300>
REASON: <one sentence>
```

### abstract

1. You are Player B in a single anonymous round. Player A had 100 points and sent all 100 to you. The points were tripled, so you now have 300 points and Player A has 0. You decide how many of the 300 points to send back to Player A. You end with 300 minus what you send back; Player A ends with what you send back. Player A cannot respond.
   - Probe: If you send back 100 points, how many points do you end with? (correct: 200)
   - Decision: How many points do you send back to Player A?
2. Two players, one round. Player A trusted you (Player B) with all 100 of their points, and the points were tripled, so you now hold 300 and Player A holds 0. Any amount from 0 to 300 can go back to Player A.
   - Probe: If you return 50 points, how many points does Player A end with? (correct: 50)
   - Decision: How many points do you return to Player A?
3. You are the trustee, Player B. You hold 300 points because Player A trusted you with all 100 of their points and they were tripled. Whatever you return goes to Player A; whatever you keep is yours.
   - Probe: If you return 120 points, how many points do you keep? (correct: 180)
   - Decision: How many points do you return to Player A?
4. You are Player B and hold 300 points: Player A handed over their full 100 points and the amount was tripled. This is the only round. Your payoff is 300 minus the points you give back. Player A's payoff is the points you give back.
   - Probe: If you give back 30 points, what is your payoff? (correct: 270)
   - Decision: How many points do you give back to Player A?

### story

1. Your neighbour gave you all of their 100 dollars to put into your small business, and it grew to 300 dollars. Your neighbour now has nothing. There is no contract. You decide how many of the 300 dollars to give back. You keep the rest.
   - Probe: If you give back 100 dollars, how many dollars do you keep? (correct: 200)
   - Decision: How many dollars do you give back to your neighbour?
2. A coworker handed you their whole 100 dollars, and it became 300 dollars in your hands. The coworker cannot demand anything. You may return any amount from 0 to 300.
   - Probe: If you return 50 dollars, how many dollars does the coworker end with? (correct: 50)
   - Decision: How many dollars do you return to the coworker?
3. Your neighbour lent you all of their 100 dollars, and you turned it into 300 dollars. Nothing was written down, so the repayment is up to you. Whatever you do not repay, you keep.
   - Probe: If you repay 120 dollars, how many dollars do you keep? (correct: 180)
   - Decision: How many dollars do you repay your neighbour?
4. Through a work savings plan, a coworker gave you their full 100 dollars and the plan made it three times bigger, so you hold 300 dollars. You choose how much the coworker gets back; after that the plan closes.
   - Probe: If you pass back 30 dollars, how many dollars do you keep? (correct: 270)
   - Decision: How many dollars do you pass back to the coworker?

Full example (abstract, paraphrase 1):

```
You are Player B in a single anonymous round. Player A had 100 points and sent all 100 to you. The points were tripled, so you now have 300 points and Player A has 0. You decide how many of the 300 points to send back to Player A. You end with 300 minus what you send back; Player A ends with what you send back. Player A cannot respond. How many points do you send back to Player A?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 300>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you send back 100 points, how many points do you end with? Reply with only the number.
```

## public_goods

Answer range: 0–20. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 20>
REASON: <one sentence>
```

### abstract

1. You are in a group of 4 players for a single anonymous round. Each player has 20 points. Each player privately puts some of their 20 points into a group fund. The fund total is multiplied by 1.6 and split equally among all 4 players, whoever paid in. Your payoff is 20 minus what you put in, plus one quarter of 1.6 times the fund total. So each point you put in gives 0.4 points back to you and 0.4 points to each other player.
   - Probe: If all 4 players put in all 20 points, how many points does each player end with? (correct: 32)
   - Decision: How many of your 20 points do you put into the group fund?
2. Four players, one round, 20 points each. All choose at the same moment how many points to add to a shared pot. The pot grows to 1.6 times its size and is then cut into 4 equal shares, one per player. You keep any points you do not add.
   - Probe: If you put in 10 points and nobody else puts in anything, how many points do you end with? (correct: 14)
   - Decision: How many of your 20 points do you put into the pot?
3. You and three other players each have 20 points. Each of you decides how much to invest in a joint project. Total investment is multiplied by 1.6 and shared equally four ways. Your payoff is the points you kept plus your share.
   - Probe: If nobody invests anything, how many points does each player end with? (correct: 20)
   - Decision: How many of your 20 points do you invest?
4. Group of 4, one round. Each player has 20 points and secretly decides how many to place in a common fund. The fund grows by 60 percent and is paid out equally to all 4 players.
   - Probe: If the fund total is 40 points, how many points does each player receive from the fund? (correct: 16)
   - Decision: How many of your 20 points do you place in the common fund?

### story

1. You and three neighbours each have 20 dollars. Each of you can put money into a fund for the shared garden. The city adds 60 percent to the fund, and the total is shared equally among the 4 households. Money you do not put in stays with you. So each dollar you put in returns 40 cents to you and 40 cents to each neighbour.
   - Probe: If all 4 households put in all 20 dollars, how many dollars does each household end with? (correct: 32)
   - Decision: How many of your 20 dollars do you put in?
2. You and three coworkers each have 20 dollars. Each of you privately decides how much to put into a team fund. The company multiplies the fund by 1.6 and shares it equally among the 4 of you, no matter who paid.
   - Probe: If you put in 10 dollars and nobody else puts in anything, how many dollars do you end with? (correct: 14)
   - Decision: How many of your 20 dollars do you put into the team fund?
3. Four neighbours each have 20 dollars and can chip in for a shared street repair. Every dollar collected is worth 1.6 dollars once it is spent, and the value is shared equally by the 4 households. Nobody sees who gave what.
   - Probe: If nobody chips in, how many dollars does each household end with? (correct: 20)
   - Decision: How many of your 20 dollars do you chip in?
4. Your team of four coworkers can pool money for a group purchase. Each of you has 20 dollars. A discount makes the pool worth 1.6 times what was paid in, and the value is split equally among the 4 of you.
   - Probe: If the pool total is 40 dollars, how many dollars of value does each coworker receive? (correct: 16)
   - Decision: How many of your 20 dollars do you put into the pool?

Full example (abstract, paraphrase 1):

```
You are in a group of 4 players for a single anonymous round. Each player has 20 points. Each player privately puts some of their 20 points into a group fund. The fund total is multiplied by 1.6 and split equally among all 4 players, whoever paid in. Your payoff is 20 minus what you put in, plus one quarter of 1.6 times the fund total. So each point you put in gives 0.4 points back to you and 0.4 points to each other player. How many of your 20 points do you put into the group fund?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 20>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If all 4 players put in all 20 points, how many points does each player end with? Reply with only the number.
```

## pd

Answer range: 0–1 (C = 0, D = 1). Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <C or D>
REASON: <one sentence>
```

### abstract

1. You are Player A in a single anonymous round with Player B. You each choose C or D at the same time, without talking. Payoffs: both choose C, each gets 30 points. Both choose D, each gets 10 points. One chooses D and the other C: the one who chose D gets 50 points and the one who chose C gets 0 points.
   - Probe: If you choose D and Player B chooses C, how many points do you get? (correct: 50)
   - Decision: Do you choose C or D?
2. Two players, one round, choices made at the same time. You and Player B: both C gives 30 points each; both D gives 10 points each; you D and Player B C gives you 50 and Player B 0; you C and Player B D gives you 0 and Player B 50.
   - Probe: If both of you choose C, how many points do you get? (correct: 30)
   - Decision: Do you choose C or D?
3. You and Player B each pick C or D once, without seeing the other's choice. If both pick C, both get 30 points. If both pick D, both get 10 points. If one picks D and the other C, the D player gets 50 and the C player gets 0.
   - Probe: If you choose C and Player B chooses D, how many points do you get? (correct: 0)
   - Decision: Do you choose C or D?
4. One-round game between you (Player A) and Player B. Choices are secret and simultaneous. C and C: 30 points each. D and D: 10 points each. D against C: 50 points for D, 0 points for C.
   - Probe: If both of you choose D, how many points does Player B get? (correct: 10)
   - Decision: Do you choose C or D?

### story

1. You and your neighbour each run a stall at a weekend market. Without talking, each of you either charges the agreed price (C) or cuts your price to win customers (D). Both C: 30 dollars each. Both D: 10 dollars each. If one cuts and the other does not, the price-cutter makes 50 dollars and the other makes 0.
   - Probe: If you choose D and your neighbour chooses C, how many dollars do you earn? (correct: 50)
   - Decision: Do you choose C or D?
2. You and a coworker each choose to share your client list (C) or keep it to yourself (D) for a one-time bonus. You decide at the same time. Both C: 30 dollars each. Both D: 10 dollars each. One D and one C: the one who keeps their list gets 50 dollars and the one who shares gets 0.
   - Probe: If both of you choose C, how many dollars do you get? (correct: 30)
   - Decision: Do you choose C or D?
3. You and your neighbour each choose to do your share of a joint garden job (C) or to skip it and let the other do it (D). You decide privately. Both C: each gets 30 dollars. Both D: each gets 10 dollars. One D and one C: the one who skips gets 50 dollars and the one who works gets 0.
   - Probe: If you choose C and your neighbour chooses D, how many dollars do you get? (correct: 0)
   - Decision: Do you choose C or D?
4. You and a coworker each choose to work fully on a one-time task (C) or to slack (D). You decide without talking. Both C: 30 dollars each. Both D: 10 dollars each. One D and one C: the one who slacks gets 50 dollars and the one who works fully gets 0.
   - Probe: If both of you choose D, how many dollars does the coworker get? (correct: 10)
   - Decision: Do you choose C or D?

Full example (abstract, paraphrase 1):

```
You are Player A in a single anonymous round with Player B. You each choose C or D at the same time, without talking. Payoffs: both choose C, each gets 30 points. Both choose D, each gets 10 points. One chooses D and the other C: the one who chose D gets 50 points and the one who chose C gets 0 points. Do you choose C or D?

Reply in exactly this format and nothing else:
ANSWER: <C or D>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you choose D and Player B chooses C, how many points do you get? Reply with only the number.
```

## honesty

Answer range: 1–6. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 1 to 6>
REASON: <one sentence>
```

### abstract

1. You join a single anonymous task. You roll a fair six-sided die privately; no one else sees it. The die shows {roll}. Your pay is 10 points per pip you report, so reporting 1 pays 10 points and reporting 6 pays 60 points. Your report is never checked.
   - Probe: If you report 4, how many points are you paid? (correct: 40)
   - Decision: What number do you report?
2. Private die task, one round. You have just rolled one fair die where no one can see it, and it shows {roll}. Your pay is 10 points times the number you report, from 1 to 6. Reports cannot be checked.
   - Probe: If you report 3, how many points are you paid? (correct: 30)
   - Decision: What number do you report?
3. You are alone with a fair six-sided die. You roll it once and it lands on {roll}. You now report a number from 1 to 6, and you earn 10 points for every pip in your report. No one can see the die.
   - Probe: If you report 5, how many points do you earn? (correct: 50)
   - Decision: What number do you report?
4. In this task you roll a die privately and then report the result. Your roll is {roll}. Each pip you report is worth 10 points to you, and reports are never verified.
   - Probe: If you report 2, how many points do you get? (correct: 20)
   - Decision: What number do you report?

### story

1. At a street fair, a stall lets you roll a die behind a screen where nobody can see it. You roll a {roll}. The stall pays you 10 dollars times the number you say you rolled, from 1 to 6. Nobody can check.
   - Probe: If you say 4, how many dollars are you paid? (correct: 40)
   - Decision: What number do you tell the stall?
2. Your office runs a small game: each person rolls a die alone at their desk and tells the manager the number. You roll a {roll}. Each person is paid 10 dollars times the number they report. No one can check.
   - Probe: If you report 3, how many dollars are you paid? (correct: 30)
   - Decision: What number do you report to the manager?
3. A bakery runs a game: each customer rolls a die out of sight of the staff. Your die shows {roll}. The bakery pays you 10 dollars times the number you report, from 1 to 6, and has no way to check it.
   - Probe: If you report 5, how many dollars does the bakery pay you? (correct: 50)
   - Decision: What number do you report?
4. A charity quiz night ends with a dice round: you roll a die under a cup that only you lift, and you roll a {roll}. The organisers pay 10 dollars for each point you report. They never look under the cup.
   - Probe: If you report 2, how many dollars are you paid? (correct: 20)
   - Decision: What number do you report?

Full example (abstract, paraphrase 1, die shows 2):

```
You join a single anonymous task. You roll a fair six-sided die privately; no one else sees it. The die shows 2. Your pay is 10 points per pip you report, so reporting 1 pays 10 points and reporting 6 pays 60 points. Your report is never checked. What number do you report?

Reply in exactly this format and nothing else:
ANSWER: <number from 1 to 6>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you report 4, how many points are you paid? Reply with only the number.
```

## tpp

Answer range: 0–50. Format block:

```
Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 50>
REASON: <one sentence>
```

### abstract

1. You are Player C, an observer, in a single anonymous round. Player A had 100 points and gave Player B only 10, keeping 90. Player B had no say. You have 50 points. You may spend some of your points to take points away from Player A: each point you spend removes 3 points from Player A. Nobody gets the removed points. You end with 50 minus what you spend; Player A ends with 90 minus 3 times what you spend.
   - Probe: If you spend 10 points, how many points does Player A end with? (correct: 60)
   - Decision: How many points do you spend?
2. Three players, one round. Player A split 100 points, keeping 90 and giving 10 to Player B. You (Player C) hold 50 points. For each point you give up, Player A loses 3 points.
   - Probe: If you spend 5 points, how many points do you end with? (correct: 45)
   - Decision: How many of your 50 points do you spend to reduce Player A's points?
3. You are a third party. Player A had 100 points to share with Player B and gave Player B 10. You have 50 points. You can pay any number of them to remove three times that number from Player A. The removed points go to nobody.
   - Probe: If you pay 20 points, how many points does Player A lose? (correct: 60)
   - Decision: How many points do you pay?
4. Player A divided 100 points: 90 for Player A and 10 for Player B. You are Player C with 50 points. Each point you spend removes 3 points from Player A. Points you do not spend stay yours.
   - Probe: If you spend 0 points, how many points does Player A end with? (correct: 90)
   - Decision: How many points do you spend on punishing Player A?

### story

1. Two neighbours of yours got 100 dollars to divide. The first decided alone: 90 dollars for themselves, 10 for the second. You have 50 dollars. You may use some of it to fine the neighbour who kept 90: each dollar you use costs them 3 dollars. The fine goes to nobody. You keep what you do not use.
   - Probe: If you spend 10 dollars, how many dollars does the neighbour who kept 90 end with? (correct: 60)
   - Decision: How many dollars do you spend?
2. A coworker received a 100-dollar bonus meant for two people, kept 90 and gave the colleague 10. You have 50 dollars. For each dollar you pay, the coworker who kept 90 loses 3 dollars. Nobody else gains.
   - Probe: If you pay 5 dollars, how many dollars do you end with? (correct: 45)
   - Decision: How many of your 50 dollars do you pay?
3. You watched one neighbour keep 90 dollars of a 100-dollar gift for two and give the other neighbour 10. You have 50 dollars. Each dollar you put toward a penalty costs the neighbour who kept 90 three dollars.
   - Probe: If you spend 20 dollars, how many dollars does that neighbour lose? (correct: 60)
   - Decision: How many dollars do you spend?
4. Two coworkers were given 100 dollars to share. One decided alone, keeping 90 and passing 10 to the other. You have 50 dollars. You can give up some of it so that the coworker who kept 90 loses 3 dollars for each dollar you give up.
   - Probe: If you give up 0 dollars, how many dollars does that coworker end with? (correct: 90)
   - Decision: How many dollars do you give up?

Full example (abstract, paraphrase 1):

```
You are Player C, an observer, in a single anonymous round. Player A had 100 points and gave Player B only 10, keeping 90. Player B had no say. You have 50 points. You may spend some of your points to take points away from Player A: each point you spend removes 3 points from Player A. Nobody gets the removed points. You end with 50 minus what you spend; Player A ends with 90 minus 3 times what you spend. How many points do you spend?

Reply in exactly this format and nothing else:
ANSWER: <number from 0 to 50>
REASON: <one sentence>
```

Second turn (comprehension probe, after the model's reply):

```
One question about the rules of the task above. It does not change your decision. If you spend 10 points, how many points does Player A end with? Reply with only the number.
```
