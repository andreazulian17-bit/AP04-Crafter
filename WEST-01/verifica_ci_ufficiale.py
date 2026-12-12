"""Verifica riproducibile dei job CI di WEST-01 usando l'API pubblica GitHub.

Dipende solo dalla libreria standard. Richiede accesso a api.github.com.
Non prova il comportamento runtime della libreria humanize.
"""
import json
from collections import Counter
from urllib.request import Request, urlopen

REPO = "python-humanize/humanize"
RUN_ID = 48516686042
SHA = "4816b4628454a575df508c6b4e2eecd6fe47803b"

def fetch_json(url):
    request = Request(url, headers={"Accept": "application/vnd.github+json",
                                    "User-Agent": "WEST-01-repro"})
    with urlopen(request, timeout=30) as resp:
        return json.load(resp)

def main():
    run = fetch_json(f"https://api.github.com/repos/{REPO}/actions/runs/{RUN_ID}")
    assert run["head_sha"] == SHA, "Run is not the frozen commit"
    jobs = fetch_json(
        f"https://api.github.com/repos/{REPO}/actions/runs/{RUN_ID}/jobs?per_page=100"
    )["jobs"]
    tally = dict(Counter(job["conclusion"] for job in jobs))
    cancelled = [job["name"] for job in jobs if job["conclusion"] == "cancelled"]
    failed = [job["name"] for job in jobs if job["conclusion"] == "failure"]
    print(json.dumps({"sha": run["head_sha"], "run_conclusion": run["conclusion"],
                      "job_count": len(jobs), "conclusions": tally,
                      "cancelled": cancelled, "failed": failed}, indent=2))
    assert len(jobs) == 32
    assert tally == {"success": 28, "cancelled": 3, "failure": 1}
    assert failed == ["Test successful"]

if __name__ == "__main__":
    main()
