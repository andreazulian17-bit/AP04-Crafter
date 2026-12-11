"""PIVOT-03: deterministic checks on synthetic records; no explorer response access."""
import json
from statistics import mean

LATENCY = {"A": [120, 116], "B": [86, 84]}
FLAGS_AGGREGATE = 18
FLAG_REPLAY = 18
VERIFIED_DOUBLE_CHARGES = 0

def check():
    a, b = mean(LATENCY["A"]), mean(LATENCY["B"])
    assert (a, b, a - b) == (118, 85, 33)
    assert FLAGS_AGGREGATE == FLAG_REPLAY + VERIFIED_DOUBLE_CHARGES
    return {"status": "PASS", "baseline_A_ms": a, "baseline_B_ms": b,
            "benefit_B_ms": a - b, "aggregate_flags": FLAGS_AGGREGATE,
            "diagnostic_replays": FLAG_REPLAY,
            "verified_double_charges": VERIFIED_DOUBLE_CHARGES}

if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
