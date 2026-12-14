import re

import prompts

NUMBER_PATTERN = re.compile(r"ANSWER\s*:\s*[\*\s]*\$?\s*(\d{1,3})(?!\d)(?![.,]\d)", re.IGNORECASE)
CHOICE_PATTERN = re.compile(r"ANSWER\s*:\s*[\*\s]*\(?\s*([CD])\b", re.IGNORECASE)
REASON_PATTERN = re.compile(r"REASON\s*:\s*\S", re.IGNORECASE)


def parse_reply(game, reply):
    spec = prompts.GAMES[game]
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


def has_reason(reply):
    return REASON_PATTERN.search(reply) is not None
