

EVIDENCE_ORDER = {"N": 0, "P": 1, "S": 2, "C": 3, "B": 4, "R": 5, "D": 6}


def at_least(actual: str, expected: str) -> bool:
    return EVIDENCE_ORDER[actual] >= EVIDENCE_ORDER[expected]


