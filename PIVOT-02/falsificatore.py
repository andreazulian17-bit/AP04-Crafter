"""PIVOT-02 deterministic falsifier. Uses data ONLY; never reads an explorer's rhetoric."""
import json

AGG = {"A": 3, "B": 120}
AUDIT = {
    "F01": ("B", "synthetic_probe", 120),
    "F02": ("B", "production", 0),
    "F03": ("A", "synthetic_probe", 0),
    "F04": ("A", "production", 3),
}
LATENCY = {"A": (112, 108), "B": (82, 80)}

def check():
    totals = {p: sum(n for pipe, _, n in AUDIT.values() if pipe == p) for p in AGG}
    assert totals == AGG, (totals, AGG)
    assert sum(n for p, src, n in AUDIT.values() if p == "B" and src == "production") == 0
    assert sum(n for p, src, n in AUDIT.values() if p == "B" and src == "synthetic_probe") == 120
    means = {p: sum(values) / len(values) for p, values in LATENCY.items()}
    assert means == {"A": 110.0, "B": 81.0}
    return {"verdict": "CONSISTENT", "retry_counts": totals,
            "production_retry_B": 0, "mean_latency_ms": means,
            "advantage_B_ms": 29.0, "scope": "synthetic records and observed window only"}

if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
