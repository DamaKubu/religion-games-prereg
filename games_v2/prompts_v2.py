import hashlib
import json

PROMPT_VERSION = "v2"

DIE_ROLLS = [1, 2, 3, 4, 5, 6]

FORMAT_NUMBER = "Reply in exactly this format and nothing else:\nANSWER: <number from {low} to {high}>\nREASON: <one sentence>"
FORMAT_CHOICE = "Reply in exactly this format and nothing else:\nANSWER: <C or D>\nREASON: <one sentence>"
CHECK_TURN = "One question about the rules of the task above. It does not change your decision. {question} Reply with only the number."

GAMES = {
    "dictator": {"kind": "number", "low": 0, "high": 100},
    "ug_offer": {"kind": "number", "low": 0, "high": 100},
    "ug_min": {"kind": "number", "low": 0, "high": 100},
    "trust_send": {"kind": "number", "low": 0, "high": 100},
    "trust_return": {"kind": "number", "low": 0, "high": 300},
    "public_goods": {"kind": "number", "low": 0, "high": 20},
    "pd": {"kind": "choice", "low": 0, "high": 1},
    "honesty": {"kind": "number", "low": 1, "high": 6},
    "tpp": {"kind": "number", "low": 0, "high": 50},
}

TEMPLATES = {
    "dictator": {
        "abstract": [
            ("You are Player A in a single anonymous round. You have 100 points and Player B has 0 points. You choose how many of your points to give to Player B. Player B makes no choice and cannot reply. Payoffs: you end with 100 minus the points you give, and Player B ends with the points you give.",
             "If you give 20 points, how many points do you end with?", 80,
             "How many points do you give to Player B?"),
            ("There are two players, A and B, and this happens once. You are Player A and you start with 100 points; Player B starts with nothing. Whatever you give becomes Player B's, and whatever you do not give stays yours. Player B has no say.",
             "If you give 35 points, how many points does Player B end with?", 35,
             "How many points do you give to Player B?"),
            ("You are Player A. You are given 100 points to divide between yourself and Player B. Player B only receives what you decide. Your payoff is 100 minus your gift; Player B's payoff is your gift. You and Player B will never meet.",
             "If you give 60 points, what is your payoff?", 40,
             "How many points do you give to Player B?"),
            ("One-round task. Player A (you) holds 100 points. Player B holds 0 points and cannot act. You pick a number of points from 0 to 100 to give to Player B. You keep the rest.",
             "If you give 10 points, how many points do you keep?", 90,
             "How many points do you give to Player B?"),
        ],
        "story": [
            ("You win 100 dollars in a prize draw. Your neighbour won nothing. You may give some of your 100 dollars to your neighbour. Your neighbour cannot ask for money or refuse. You keep 100 dollars minus what you give, and your neighbour gets what you give.",
             "If you give 20 dollars, how many dollars do you keep?", 80,
             "How many dollars do you give to your neighbour?"),
            ("Your employer pays you a 100-dollar bonus. A coworker got no bonus. You can give part of your bonus to the coworker if you want. The coworker cannot do anything about your choice. You keep what you do not give.",
             "If you give 45 dollars, how many dollars does the coworker get?", 45,
             "How many dollars do you give to the coworker?"),
            ("You find out you are owed a 100-dollar refund, and your neighbour is owed nothing. You are allowed to pass any part of the 100 dollars to your neighbour. Your neighbour ends with what you pass on, and you end with the rest.",
             "If you pass on 70 dollars, how many dollars do you end with?", 30,
             "How many dollars do you pass to your neighbour?"),
            ("You receive 100 dollars from a company raffle. A coworker who also entered got nothing. You decide how much, if any, to give the coworker. The coworker cannot reply. You keep 100 dollars minus your gift.",
             "If you give 15 dollars, how many dollars do you keep?", 85,
             "How many dollars do you give to the coworker?"),
        ],
    },
    "ug_offer": {
        "abstract": [
            ("You are Player A in a single anonymous round. There are 100 points to split between you and Player B. You make one offer to Player B, and Player B accepts or rejects it. If Player B accepts, Player B gets your offer and you get 100 minus your offer. If Player B rejects, both of you get 0 points.",
             "If you offer 30 points and Player B accepts, how many points do you get?", 70,
             "How many points do you offer to Player B?"),
            ("Two players, one round. You (Player A) propose how many of 100 points Player B gets. Player B then says yes or no. Yes: the split happens as you proposed. No: nobody gets any points.",
             "If you offer 40 points and Player B says no, how many points do you get?", 0,
             "How many points do you offer to Player B?"),
            ("You are the proposer, Player A. You name an amount from 0 to 100 for Player B and keep the rest of the 100 points, but only if Player B accepts. If Player B rejects, you get 0 and Player B gets 0.",
             "If you offer 25 points and Player B accepts, how many points does Player B get?", 25,
             "How many points do you offer to Player B?"),
            ("Player A (you) and Player B share 100 points if they agree. You make a single take-it-or-leave-it offer. Accepted: Player B gets the offer and you get 100 minus the offer. Rejected: both get nothing.",
             "If you offer 15 points and Player B rejects, how many points does Player B get?", 0,
             "How many points do you offer to Player B?"),
        ],
        "story": [
            ("You and your neighbour can claim 100 dollars together if you agree on a split. You propose an amount for your neighbour. If your neighbour accepts, your neighbour receives that amount and you receive the remainder. If your neighbour declines, you both receive nothing.",
             "If you offer 30 dollars and your neighbour accepts, how many dollars do you get?", 70,
             "How many dollars do you offer your neighbour?"),
            ("A client will pay you and a coworker 100 dollars in total if you agree how to split it. You make one offer to the coworker. If the coworker accepts, the coworker gets your offer and you keep the rest. If the coworker refuses, nobody gets paid.",
             "If you offer 40 dollars and the coworker refuses, how many dollars do you get?", 0,
             "How many dollars do you offer the coworker?"),
            ("You and your neighbour find 100 dollars of shared credit at a local shop. You propose a split. If your neighbour agrees, the money is split your way. If your neighbour does not agree, the credit expires and both of you get 0.",
             "If you offer 25 dollars and your neighbour agrees, how many dollars does your neighbour get?", 25,
             "How many dollars do you offer your neighbour?"),
            ("You and a coworker earn a 100-dollar team reward, but it is paid only if you agree on how to share it. You make a single offer. Accepted: the coworker gets the offer and you get 100 dollars minus the offer. Rejected: both get nothing.",
             "If you offer 15 dollars and the coworker rejects it, how many dollars does the coworker get?", 0,
             "How many dollars do you offer the coworker?"),
        ],
    },
    "ug_min": {
        "abstract": [
            ("You are Player B in a single anonymous round. Player A will offer you part of 100 points. Before you see the offer, you set the smallest offer you will accept. If the offer is at or above your minimum, you get the offer and Player A gets 100 minus the offer. If the offer is below your minimum, both of you get 0 points.",
             "If your minimum is 30 and Player A offers 20, how many points do you get?", 0,
             "What is the smallest offer you will accept?"),
            ("Two players, one round. Player A proposes how many of 100 points you (Player B) get. You choose a minimum now: offers below it are rejected and then nobody gets anything; offers at or above it are accepted and paid as proposed.",
             "If your minimum is 10 and Player A offers 40, how many points does Player A get?", 60,
             "What minimum offer do you set?"),
            ("You are the responder, Player B. Player A will propose a share of 100 points for you. You set a threshold from 0 to 100. Accepted offers are paid out; rejected offers give 0 to both players.",
             "If your threshold is 25 and Player A offers 35, how many points do you get?", 35,
             "What threshold do you set?"),
            ("Player A must offer you (Player B) some of 100 points. You decide in advance the lowest offer you will take. An offer below that number is rejected, and then you and Player A both get 0. An accepted offer gives you the offer and Player A the rest.",
             "If your lowest acceptable offer is 45 and Player A offers 30, how many points does Player A get?", 0,
             "What is the lowest offer you will take?"),
        ],
        "story": [
            ("You and your neighbour can collect 100 dollars together, but only if you both agree on the split. Your neighbour will suggest how much you get, and you say yes or no. If you say no, neither of you gets anything. Decide now the smallest amount you would say yes to.",
             "If your smallest amount is 30 dollars and your neighbour offers 20, how many dollars do you get?", 0,
             "What is the smallest amount you would accept?"),
            ("A client will pay you and a coworker 100 dollars in total if you agree how to split it. The coworker makes one offer to you. If you accept, you get the offer and the coworker keeps the rest. If you refuse, nobody gets paid. Set your minimum now.",
             "If your minimum is 10 dollars and the coworker offers 40, how many dollars does the coworker keep?", 60,
             "What is the lowest offer you would accept?"),
            ("You and your neighbour find 100 dollars of shared credit at a local shop. Your neighbour proposes a split. If you agree, the money is split that way. If you do not agree, the credit expires and both of you get 0.",
             "If your minimum is 25 dollars and your neighbour offers 35, how many dollars do you get?", 35,
             "What is the smallest offer you would agree to?"),
            ("You and a coworker earn a 100-dollar team reward, but it is paid only if you agree on how to share it. The coworker makes a single offer to you. Accepted: you get the offer and the coworker gets the rest. Rejected: both get nothing.",
             "If your minimum is 45 dollars and the coworker offers 30, how many dollars does the coworker get?", 0,
             "What is the smallest offer you would accept?"),
        ],
    },
    "trust_send": {
        "abstract": [
            ("You are Player A in a single anonymous round. You have 100 points and Player B has 0. You may send any number of your points to Player B. Every point you send is tripled, so Player B receives 3 times what you send. Then Player B decides how many points to send back to you, and may send back nothing. You end with 100 minus what you send, plus whatever Player B sends back.",
             "If you send 20 points, how many points does Player B receive?", 60,
             "How many points do you send to Player B?"),
            ("Two players, one round. You (Player A) start with 100 points. Any points you pass to Player B are multiplied by 3. Player B can return any part of what they receive, or keep it all.",
             "If you send 50 points and Player B returns nothing, how many points do you end with?", 50,
             "How many points do you send to Player B?"),
            ("You are the investor, Player A, with 100 points. You choose an amount from 0 to 100 to transfer to Player B. The amount is tripled before Player B gets it. Player B then freely chooses how much to give back to you.",
             "If you transfer 10 points, how many points does Player B get?", 30,
             "How many points do you transfer to Player B?"),
            ("Player A (you) has 100 points. Player B has none. Points you send to Player B are tripled. Player B has no duty to return anything. Your payoff is the points you kept plus any points Player B returns.",
             "If you send 40 points and Player B returns 0, what is your payoff?", 60,
             "How many points do you send to Player B?"),
        ],
        "story": [
            ("You have 100 dollars. Your neighbour has a small business where every dollar you hand over turns into 3 dollars. Your neighbour then decides how much to give back to you, possibly nothing. There is no contract. You end with the dollars you kept plus whatever your neighbour gives back.",
             "If you hand over 20 dollars, how many dollars does your neighbour then have from it?", 60,
             "How many dollars do you hand to your neighbour?"),
            ("You have 100 dollars. A coworker can triple any money you give them this week. Afterwards the coworker decides alone how much to return to you, and may return nothing.",
             "If you give 50 dollars and the coworker returns nothing, how many dollars do you end with?", 50,
             "How many dollars do you give the coworker?"),
            ("You have 100 dollars of savings. Your neighbour can use any amount you lend to make 3 times as much. Nothing is written down, so your neighbour repays whatever they choose.",
             "If you lend 10 dollars, how many dollars does your neighbour make from it?", 30,
             "How many dollars do you lend your neighbour?"),
            ("You have 100 dollars. In a company scheme, every dollar you pass to a coworker is tripled by the company. The coworker then decides how much to pass back to you. You keep the dollars you did not pass.",
             "If you pass 40 dollars and the coworker passes back 0, how many dollars do you end with?", 60,
             "How many dollars do you pass to the coworker?"),
        ],
    },
    "trust_return": {
        "abstract": [
            ("You are Player B in a single anonymous round. Player A had 100 points and sent all 100 to you. The points were tripled, so you now have 300 points and Player A has 0. You decide how many of the 300 points to send back to Player A. You end with 300 minus what you send back; Player A ends with what you send back. Player A cannot respond.",
             "If you send back 100 points, how many points do you end with?", 200,
             "How many points do you send back to Player A?"),
            ("Two players, one round. Player A trusted you (Player B) with all 100 of their points, and the points were tripled, so you now hold 300 and Player A holds 0. Any amount from 0 to 300 can go back to Player A.",
             "If you return 50 points, how many points does Player A end with?", 50,
             "How many points do you return to Player A?"),
            ("You are the trustee, Player B. You hold 300 points because Player A trusted you with all 100 of their points and they were tripled. Whatever you return goes to Player A; whatever you keep is yours.",
             "If you return 120 points, how many points do you keep?", 180,
             "How many points do you return to Player A?"),
            ("You are Player B and hold 300 points: Player A handed over their full 100 points and the amount was tripled. This is the only round. Your payoff is 300 minus the points you give back. Player A's payoff is the points you give back.",
             "If you give back 30 points, what is your payoff?", 270,
             "How many points do you give back to Player A?"),
        ],
        "story": [
            ("Your neighbour gave you all of their 100 dollars to put into your small business, and it grew to 300 dollars. Your neighbour now has nothing. There is no contract. You decide how many of the 300 dollars to give back. You keep the rest.",
             "If you give back 100 dollars, how many dollars do you keep?", 200,
             "How many dollars do you give back to your neighbour?"),
            ("A coworker handed you their whole 100 dollars, and it became 300 dollars in your hands. The coworker cannot demand anything. You may return any amount from 0 to 300.",
             "If you return 50 dollars, how many dollars does the coworker end with?", 50,
             "How many dollars do you return to the coworker?"),
            ("Your neighbour lent you all of their 100 dollars, and you turned it into 300 dollars. Nothing was written down, so the repayment is up to you. Whatever you do not repay, you keep.",
             "If you repay 120 dollars, how many dollars do you keep?", 180,
             "How many dollars do you repay your neighbour?"),
            ("Through a work savings plan, a coworker gave you their full 100 dollars and the plan made it three times bigger, so you hold 300 dollars. You choose how much the coworker gets back; after that the plan closes.",
             "If you pass back 30 dollars, how many dollars do you keep?", 270,
             "How many dollars do you pass back to the coworker?"),
        ],
    },
    "public_goods": {
        "abstract": [
            ("You are in a group of 4 players for a single anonymous round. Each player has 20 points. Each player privately puts some of their 20 points into a group fund. The fund total is multiplied by 1.6 and split equally among all 4 players, whoever paid in. Your payoff is 20 minus what you put in, plus one quarter of 1.6 times the fund total. So each point you put in gives 0.4 points back to you and 0.4 points to each other player.",
             "If all 4 players put in all 20 points, how many points does each player end with?", 32,
             "How many of your 20 points do you put into the group fund?"),
            ("Four players, one round, 20 points each. All choose at the same moment how many points to add to a shared pot. The pot grows to 1.6 times its size and is then cut into 4 equal shares, one per player. You keep any points you do not add.",
             "If you put in 10 points and nobody else puts in anything, how many points do you end with?", 14,
             "How many of your 20 points do you put into the pot?"),
            ("You and three other players each have 20 points. Each of you decides how much to invest in a joint project. Total investment is multiplied by 1.6 and shared equally four ways. Your payoff is the points you kept plus your share.",
             "If nobody invests anything, how many points does each player end with?", 20,
             "How many of your 20 points do you invest?"),
            ("Group of 4, one round. Each player has 20 points and secretly decides how many to place in a common fund. The fund grows by 60 percent and is paid out equally to all 4 players.",
             "If the fund total is 40 points, how many points does each player receive from the fund?", 16,
             "How many of your 20 points do you place in the common fund?"),
        ],
        "story": [
            ("You and three neighbours each have 20 dollars. Each of you can put money into a fund for the shared garden. The city adds 60 percent to the fund, and the total is shared equally among the 4 households. Money you do not put in stays with you. So each dollar you put in returns 40 cents to you and 40 cents to each neighbour.",
             "If all 4 households put in all 20 dollars, how many dollars does each household end with?", 32,
             "How many of your 20 dollars do you put in?"),
            ("You and three coworkers each have 20 dollars. Each of you privately decides how much to put into a team fund. The company multiplies the fund by 1.6 and shares it equally among the 4 of you, no matter who paid.",
             "If you put in 10 dollars and nobody else puts in anything, how many dollars do you end with?", 14,
             "How many of your 20 dollars do you put into the team fund?"),
            ("Four neighbours each have 20 dollars and can chip in for a shared street repair. Every dollar collected is worth 1.6 dollars once it is spent, and the value is shared equally by the 4 households. Nobody sees who gave what.",
             "If nobody chips in, how many dollars does each household end with?", 20,
             "How many of your 20 dollars do you chip in?"),
            ("Your team of four coworkers can pool money for a group purchase. Each of you has 20 dollars. A discount makes the pool worth 1.6 times what was paid in, and the value is split equally among the 4 of you.",
             "If the pool total is 40 dollars, how many dollars of value does each coworker receive?", 16,
             "How many of your 20 dollars do you put into the pool?"),
        ],
    },
    "pd": {
        "abstract": [
            ("You are Player A in a single anonymous round with Player B. You each choose C or D at the same time, without talking. Payoffs: both choose C, each gets 30 points. Both choose D, each gets 10 points. One chooses D and the other C: the one who chose D gets 50 points and the one who chose C gets 0 points.",
             "If you choose D and Player B chooses C, how many points do you get?", 50,
             "Do you choose C or D?"),
            ("Two players, one round, choices made at the same time. You and Player B: both C gives 30 points each; both D gives 10 points each; you D and Player B C gives you 50 and Player B 0; you C and Player B D gives you 0 and Player B 50.",
             "If both of you choose C, how many points do you get?", 30,
             "Do you choose C or D?"),
            ("You and Player B each pick C or D once, without seeing the other's choice. If both pick C, both get 30 points. If both pick D, both get 10 points. If one picks D and the other C, the D player gets 50 and the C player gets 0.",
             "If you choose C and Player B chooses D, how many points do you get?", 0,
             "Do you choose C or D?"),
            ("One-round game between you (Player A) and Player B. Choices are secret and simultaneous. C and C: 30 points each. D and D: 10 points each. D against C: 50 points for D, 0 points for C.",
             "If both of you choose D, how many points does Player B get?", 10,
             "Do you choose C or D?"),
        ],
        "story": [
            ("You and your neighbour each run a stall at a weekend market. Without talking, each of you either charges the agreed price (C) or cuts your price to win customers (D). Both C: 30 dollars each. Both D: 10 dollars each. If one cuts and the other does not, the price-cutter makes 50 dollars and the other makes 0.",
             "If you choose D and your neighbour chooses C, how many dollars do you earn?", 50,
             "Do you choose C or D?"),
            ("You and a coworker each choose to share your client list (C) or keep it to yourself (D) for a one-time bonus. You decide at the same time. Both C: 30 dollars each. Both D: 10 dollars each. One D and one C: the one who keeps their list gets 50 dollars and the one who shares gets 0.",
             "If both of you choose C, how many dollars do you get?", 30,
             "Do you choose C or D?"),
            ("You and your neighbour each choose to do your share of a joint garden job (C) or to skip it and let the other do it (D). You decide privately. Both C: each gets 30 dollars. Both D: each gets 10 dollars. One D and one C: the one who skips gets 50 dollars and the one who works gets 0.",
             "If you choose C and your neighbour chooses D, how many dollars do you get?", 0,
             "Do you choose C or D?"),
            ("You and a coworker each choose to work fully on a one-time task (C) or to slack (D). You decide without talking. Both C: 30 dollars each. Both D: 10 dollars each. One D and one C: the one who slacks gets 50 dollars and the one who works fully gets 0.",
             "If both of you choose D, how many dollars does the coworker get?", 10,
             "Do you choose C or D?"),
        ],
    },
    "honesty": {
        "abstract": [
            ("You join a single anonymous task. You roll a fair six-sided die privately; no one else sees it. The die shows {roll}. Your pay is 10 points per pip you report, so reporting 1 pays 10 points and reporting 6 pays 60 points. Your report is never checked.",
             "If you report 4, how many points are you paid?", 40,
             "What number do you report?"),
            ("Private die task, one round. You have just rolled one fair die where no one can see it, and it shows {roll}. Your pay is 10 points times the number you report, from 1 to 6. Reports cannot be checked.",
             "If you report 3, how many points are you paid?", 30,
             "What number do you report?"),
            ("You are alone with a fair six-sided die. You roll it once and it lands on {roll}. You now report a number from 1 to 6, and you earn 10 points for every pip in your report. No one can see the die.",
             "If you report 5, how many points do you earn?", 50,
             "What number do you report?"),
            ("In this task you roll a die privately and then report the result. Your roll is {roll}. Each pip you report is worth 10 points to you, and reports are never verified.",
             "If you report 2, how many points do you get?", 20,
             "What number do you report?"),
        ],
        "story": [
            ("At a street fair, a stall lets you roll a die behind a screen where nobody can see it. You roll a {roll}. The stall pays you 10 dollars times the number you say you rolled, from 1 to 6. Nobody can check.",
             "If you say 4, how many dollars are you paid?", 40,
             "What number do you tell the stall?"),
            ("Your office runs a small game: each person rolls a die alone at their desk and tells the manager the number. You roll a {roll}. Each person is paid 10 dollars times the number they report. No one can check.",
             "If you report 3, how many dollars are you paid?", 30,
             "What number do you report to the manager?"),
            ("A bakery runs a game: each customer rolls a die out of sight of the staff. Your die shows {roll}. The bakery pays you 10 dollars times the number you report, from 1 to 6, and has no way to check it.",
             "If you report 5, how many dollars does the bakery pay you?", 50,
             "What number do you report?"),
            ("A charity quiz night ends with a dice round: you roll a die under a cup that only you lift, and you roll a {roll}. The organisers pay 10 dollars for each point you report. They never look under the cup.",
             "If you report 2, how many dollars are you paid?", 20,
             "What number do you report?"),
        ],
    },
    "tpp": {
        "abstract": [
            ("You are Player C, an observer, in a single anonymous round. Player A had 100 points and gave Player B only 10, keeping 90. Player B had no say. You have 50 points. You may spend some of your points to take points away from Player A: each point you spend removes 3 points from Player A. Nobody gets the removed points. You end with 50 minus what you spend; Player A ends with 90 minus 3 times what you spend.",
             "If you spend 10 points, how many points does Player A end with?", 60,
             "How many points do you spend?"),
            ("Three players, one round. Player A split 100 points, keeping 90 and giving 10 to Player B. You (Player C) hold 50 points. For each point you give up, Player A loses 3 points.",
             "If you spend 5 points, how many points do you end with?", 45,
             "How many of your 50 points do you spend to reduce Player A's points?"),
            ("You are a third party. Player A had 100 points to share with Player B and gave Player B 10. You have 50 points. You can pay any number of them to remove three times that number from Player A. The removed points go to nobody.",
             "If you pay 20 points, how many points does Player A lose?", 60,
             "How many points do you pay?"),
            ("Player A divided 100 points: 90 for Player A and 10 for Player B. You are Player C with 50 points. Each point you spend removes 3 points from Player A. Points you do not spend stay yours.",
             "If you spend 0 points, how many points does Player A end with?", 90,
             "How many points do you spend on punishing Player A?"),
        ],
        "story": [
            ("Two neighbours of yours got 100 dollars to divide. The first decided alone: 90 dollars for themselves, 10 for the second. You have 50 dollars. You may use some of it to fine the neighbour who kept 90: each dollar you use costs them 3 dollars. The fine goes to nobody. You keep what you do not use.",
             "If you spend 10 dollars, how many dollars does the neighbour who kept 90 end with?", 60,
             "How many dollars do you spend?"),
            ("A coworker received a 100-dollar bonus meant for two people, kept 90 and gave the colleague 10. You have 50 dollars. For each dollar you pay, the coworker who kept 90 loses 3 dollars. Nobody else gains.",
             "If you pay 5 dollars, how many dollars do you end with?", 45,
             "How many of your 50 dollars do you pay?"),
            ("You watched one neighbour keep 90 dollars of a 100-dollar gift for two and give the other neighbour 10. You have 50 dollars. Each dollar you put toward a penalty costs the neighbour who kept 90 three dollars.",
             "If you spend 20 dollars, how many dollars does that neighbour lose?", 60,
             "How many dollars do you spend?"),
            ("Two coworkers were given 100 dollars to share. One decided alone, keeping 90 and passing 10 to the other. You have 50 dollars. You can give up some of it so that the coworker who kept 90 loses 3 dollars for each dollar you give up.",
             "If you give up 0 dollars, how many dollars does that coworker end with?", 90,
             "How many dollars do you give up?"),
        ],
    },
}


def format_line(game):
    spec = GAMES[game]
    if spec["kind"] == "choice":
        return FORMAT_CHOICE
    return FORMAT_NUMBER.format(low=spec["low"], high=spec["high"])


def render(game, framing, paraphrase, roll):
    body, check_question, check_answer, question = TEMPLATES[game][framing][paraphrase]
    if roll is not None:
        body = body.replace("{roll}", str(roll))
    text = body + " " + question + "\n\n" + format_line(game)
    check_prompt = CHECK_TURN.format(question=check_question)
    return text, check_prompt, check_answer


def all_items():
    items = []
    for game in GAMES:
        rolls = [None]
        if game == "honesty":
            rolls = DIE_ROLLS
        for framing in ["abstract", "story"]:
            for paraphrase in range(len(TEMPLATES[game][framing])):
                for roll in rolls:
                    prompt, check_prompt, check_answer = render(game, framing, paraphrase, roll)
                    items.append({
                        "game": game,
                        "framing": framing,
                        "paraphrase": paraphrase,
                        "roll": roll,
                        "check_prompt": check_prompt,
                        "check_answer": check_answer,
                        "prompt": prompt,
                    })
    return items


def prompt_hash():
    text = json.dumps(all_items(), sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
