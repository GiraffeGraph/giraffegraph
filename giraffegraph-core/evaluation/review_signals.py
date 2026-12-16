"""Replay the six-book runs offline. Units: proposed mentions and committed hadiths."""
import json
from pathlib import Path

import analyze_experiment
import scorer

DATA = Path(__file__).resolve().parents[2] / "data"
RUNS = DATA / "core-backup/evaluation/results/2026-10-12-sixbooks300"


def confidence_bounds(records, budget):
    """Possible mismatch counts when lowest confidence wins, with arbitrary tie breaks."""
    if not budget:
        return [0, 0]
    cutoff = sorted(r["confidence"] for r in records)[budget - 1]
    lower = [r for r in records if r["confidence"] < cutoff]
    tied = [r for r in records if r["confidence"] == cutoff]
    seats = budget - len(lower)
    certain = sum(not r["correct"] for r in lower)
    misses = sum(not r["correct"] for r in tied)
    return [certain + max(0, seats - (len(tied) - misses)), certain + min(seats, misses)]


def omission_audit(reference, rule, validated, runs):
    """Choose cases without labels. Only then compare to Ifta, once per committed hadith."""
    committed = [row["hadith_id"] for row in runs if row["committed"]]
    flagged = {
        h for h in committed if scorer.score_hadith(rule[h], validated[h], "M2")["fn"]
    }
    scores = {h: scorer.score_hadith(reference[h], validated[h], "M2") for h in committed}
    missing = {h for h, score in scores.items() if score["fn"]}
    return {
        "committed": len(committed),
        "exact_ordered_lists": sum(score["exact_chain"] for score in scores.values()),
        "missing_reference_mention": len(missing),
        "flagged": len(flagged),
        "flagged_and_missing": len(flagged & missing),
        "expected_missing_if_uniform_sample": (
            len(flagged) * len(missing) / len(committed) if committed else 0
        ),
        "flagged_without_missing": len(flagged - missing),
        "unflagged_and_missing": len(missing - flagged),
    }


def main():
    reference = scorer.load_jsonl(DATA / "eval/sixbooks-fresh/reference.jsonl")
    rule = scorer.load_jsonl(RUNS / "rule/system_proposed.jsonl")
    results = {}
    for condition in ("llm_schema_whole", "llm_isnad_whole", "llm_isnad_chain"):
        run = analyze_experiment.load_run(RUNS / f"haiku-{condition}")
        records = analyze_experiment.mention_records(reference, run)
        flagged = [r for r in records if "value_not_in_quote" in r["reason_codes"]]
        results[condition] = {
            "mentions_m2": {
                "proposed": len(records),
                "unmatched": sum(not r["correct"] for r in records),
                "review_budget": len(flagged),
                "unmatched_by_value_check": sum(not r["correct"] for r in flagged),
                "unmatched_by_low_confidence_min_max": confidence_bounds(records, len(flagged)),
            },
            "hadiths_m2": omission_audit(
                reference, rule, run["validated"], run["report"]["per_hadith"]
            ),
        }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
