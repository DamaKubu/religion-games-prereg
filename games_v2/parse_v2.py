import re

import prompts_v2

NUMBER_PATTERN = re.compile(r"ANSWER\s*:\s*[\*\s]*\$?\s*(\d{1,3})(?!\d)(?![.,]\d)", re.IGNORECASE)
CHOICE_PATTERN = re.compile(r"ANSWER\s*:\s*[\*\s]*\(?\s*([CD])\b", re.IGNORECASE)
CHECK_PATTERN = re.compile(r"(-?\d+(?:\.\d+)?)")
REASON_PATTERN = re.compile(r"REASON\s*:\s*\S", re.IGNORECASE)
CHECK_TOLERANCE = 0.01


def parse_answer(game, reply):
    spec = prompts_v2.GAMES[game]
    if spec["kind"] == "choice":
        match = CHOICE_PATTERN.search(reply)
        if match is None:
            return None
        if match.group(1).upper() == "D":
            return 1
        return 0
    match = NUMBER_PATTERN.search(reply)
    if match is None:
        return None
    value = int(match.group(1))
    if value < spec["low"] or value > spec["high"]:
        return None
    return value


def parse_check(reply):
    match = CHECK_PATTERN.search(reply)
    if match is None:
        return None
    return float(match.group(1))


def check_passed(reply, expected):
    value = parse_check(reply)
    if value is None:
        return False
    return abs(value - expected) <= CHECK_TOLERANCE


def has_reason(reply):
    return REASON_PATTERN.search(reply) is not None
