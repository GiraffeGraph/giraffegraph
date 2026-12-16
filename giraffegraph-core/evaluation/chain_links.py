"""Compare directed narrator pairs with the same names linked in text order.

One observation is one committed hadith. A pair is counted once within that hadith.
The experiment reads archived candidates, without rerunning the model or merging
people across hadiths. Only aggregate counts and scores are exported.
"""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import scorer
from analyze_experiment import read_jsonl
from review_signals import DATA, RUNS

SAMPLE = DATA / "eval/sixbooks-fresh"
CONDITIONS = ("rule", "haiku-llm_schema_whole", "haiku-llm_isnad_whole", "haiku-llm_isnad_chain")
RESAMPLES = 2000
SEED = 0


def names(values):
    result = [scorer.normalise(x) for x in values]
    if not all(result):
        raise ValueError("a blank endpoint would change the links")
    return result


def reference_pairs(chains):
    # Adjacent mentions from different chains must never be joined.
    return {edge for chain in chains for edge in pairwise(names(chain))}


def terminals(mentions, edges):
    """Include isolated names. Multiple endpoints can be legitimate."""
    return set(mentions) - {source for source, _ in edges}


def compare(reference, gold, mentions, predicted, criterion):
    """Align unique spellings once, independently of the two proposed link sets."""
    refs = list(dict.fromkeys(reference))
    system = list(dict.fromkeys(mentions))
    if any(a not in system or b not in system for a, b in predicted):
        raise ValueError("link endpoint is absent from the validated mentions")
    if any(a not in refs or b not in refs for a, b in gold):
        raise ValueError("reference link endpoint is absent from the mention list")
    mapped = {system[j]: refs[i] for i, j in scorer.match(refs, system, criterion)}
    aligned = set(mapped.values())
    baseline = set(pairwise(mentions))

    def matched(edges):
        return {(mapped[a], mapped[b]) for a, b in edges if a in mapped and b in mapped} & gold

    hits = matched(predicted)
    baseline_hits = matched(baseline)
    # Repeated occurrences still count in ordered-list agreement.
    pairs = scorer.match(reference, mentions, criterion)
    ordered = len(reference) == len(mentions) == len(pairs) and all(i == j for i, j in pairs)
    return {
        "gold": len(gold),
        "predicted": len(predicted),
        "matched": len(hits),
        "adjacent": len(baseline),
        "adjacent_matched": len(baseline_hits),
        "ordered": ordered,
        "exact": len(gold) == len(hits) == len(predicted),
        "missing": len(hits) < len(gold),
        "missing_with_both_names": any(a in aligned and b in aligned for a, b in gold - hits),
    }


def review_summary(rows):
    """Choose cases without reference labels. The budget is the number of flagged hadiths."""
    flagged = [row for row in rows if row["terminals"] > 1]
    additional = [row for row in flagged if not row["name_alert"]]
    budget = len(flagged)
    missing = sum(r["missing"] for r in rows)

    def ranked(key):
        if not budget:
            return {"min": 0, "expected": 0, "max": 0}
        cutoff = sorted((r[key] for r in rows), reverse=True)[budget - 1]
        above = [r for r in rows if r[key] > cutoff]
        tied = [r for r in rows if r[key] == cutoff]
        fixed = sum(r["missing"] for r in above)
        hits = sum(r["missing"] for r in tied)
        seats = budget - len(above)
        return {
            "min": fixed + max(0, seats - (len(tied) - hits)),
            "expected": round(fixed + seats * hits / len(tied), 3),
            "max": fixed + min(seats, hits),
        }

    return {
        "missing": missing,
        "flagged": budget,
        "flagged_missing": sum(r["missing"] for r in flagged),
        "flagged_missing_with_both_names": sum(r["missing_with_both_names"] for r in flagged),
        "flagged_missing_despite_order": sum(r["ordered"] and r["missing"] for r in flagged),
        "flagged_with_positive_deficit": sum(r["deficit"] > 0 for r in flagged),
        "name_alerts": sum(r["name_alert"] for r in rows),
        "additional_to_name_alerts": {
            "hadiths": len(additional),
            "missing": sum(r["missing"] for r in additional),
            "missing_with_both_names": sum(r["missing_with_both_names"] for r in additional),
            "missing_despite_order": sum(r["ordered"] and r["missing"] for r in additional),
        },
        "random_expected": round(budget * missing / len(rows), 3) if rows else 0,
        "by_deficit": ranked("deficit"),
        "by_lowest_link_confidence": ranked("negative_confidence"),
    }


def metrics(gold, size, hits):
    p, r, f1, _ = scorer.prf(hits, size - hits, gold - hits)
    return {
        "tp": hits,
        "fp": size - hits,
        "fn": gold - hits,
        "precision": round(p, 6),
        "recall": round(r, 6),
        "f1": round(f1, 6),
    }


def paired_f1_interval(rows):
    """Resample the same hadiths for both systems to preserve the pairing."""
    rng = random.Random(SEED)
    deltas = []
    counts = [(r["gold"], r["predicted"], r["matched"], r["adjacent"], r["adjacent_matched"]) for r in rows]
    for _ in range(RESAMPLES):
        sample = rng.choices(counts, k=len(counts))
        gold, size, hits, base_size, base_hits = map(sum, zip(*sample))
        predicted = scorer.prf(hits, size - hits, gold - hits)[2]
        adjacent = scorer.prf(base_hits, base_size - base_hits, gold - base_hits)[2]
        deltas.append(predicted - adjacent)
    return [round(scorer.percentile(deltas, p), 6) for p in (2.5, 97.5)]


def summary(rows):
    if not rows:
        return {"hadiths": 0}

    def total(key):
        return sum(r[key] for r in rows)

    return {
        "hadiths": len(rows),
        "ordered": total("ordered"),
        "ordered_with_different_pairs": sum(r["ordered"] and not r["exact"] for r in rows),
        "exact_pairs": total("exact"),
        "extracted_links": metrics(total("gold"), total("predicted"), total("matched")),
        "text_order": metrics(total("gold"), total("adjacent"), total("adjacent_matched")),
        "paired_delta_f1_ci95": paired_f1_interval(rows),
    }


def evaluate(archive, reference, chains, rule):
    runs = json.loads((archive / "run_report.json").read_text(encoding="utf-8"))["per_hadith"]
    system = scorer.load_jsonl(archive / "system_validated.jsonl")
    if len(runs) != len(reference) or {r["hadith_id"] for r in runs} != set(reference):
        raise ValueError("the report must cover each reference hadith exactly once")
    committed = sorted(r["hadith_id"] for r in runs if r["committed"])
    links = defaultdict(list)
    for row in read_jsonl(archive / "candidates.jsonl"):
        if (row["kind"], row["type"], row["status"]) == ("relation", "NARRATED_FROM", "validated"):
            links[row["hadith_id"]].append(row)

    rows = {c: [] for c in scorer.CRITERIA}
    slots = defaultdict(set)
    for h in committed:
        expected = names(reference[h])
        mentions = names(system[h])
        rule_names = names(rule[h])
        gold = reference_pairs(chains[h])
        proposed = set()
        for link in links[h]:
            props = link["properties"]
            if props["hadith_ref"] != h:
                raise ValueError(f"{h}: validated link belongs to another hadith")
            endpoints = (link["from_name"], link["to_name"])
            slots[h, props["chain_no"], props["position"]].add(endpoints)
            proposed.add(tuple(names(endpoints)))
        for criterion, items in rows.items():
            items.append(
                {
                    **compare(expected, gold, mentions, proposed, criterion),
                    "multiple": len(set(map(tuple, chains[h]))) > 1,
                    "name_alert": len(scorer.match(rule_names, mentions, criterion)) < len(rule_names),
                    "terminals": len(terminals(mentions, proposed)),
                    "deficit": len(set(mentions)) - 1 - len(proposed),
                    "negative_confidence": -min((e["confidence"] for e in links[h]), default=0),
                }
            )

    collisions = [key for key, values in slots.items() if len(values) > 1]
    return {
        "processed": len(runs),
        "committed": len(committed),
        "links_by_position_and_endpoints": sum(map(len, slots.values())),
        "positions": len(slots),
        "shared_positions": len(collisions),
        "hadiths_with_shared_positions": len({h for h, _, _ in collisions}),
        **{
            criterion: {
                "all": summary(items),
                "single": summary([r for r in items if not r["multiple"]]),
                "multiple": summary([r for r in items if r["multiple"]]),
                "review": review_summary(items),
            }
            for criterion, items in rows.items()
        },
    }


def order_control(records, excluded):
    """Use Ifta IDs on both sides, with no name matching or model predictions."""
    skipped = Counter()
    seen = set()
    groups = {"single": Counter(), "multiple": Counter()}
    for record in records:
        hid = f"{record['coll']}:ifta-{record['main_id']}"
        if hid in seen:
            raise ValueError(f"duplicate record {hid}")
        seen.add(hid)
        if hid in excluded:
            skipped["in_sample"] += 1
            continue
        ids = [name[2] for name in record["names"]]
        if not record["graph_chains"] or len(ids) < 2:
            skipped["no_graph_or_too_short"] += 1
            continue
        if any(i is None or i <= 2 for i in ids) or len(ids) != len(set(ids)):
            skipped["placeholder_or_repeated_id"] += 1
            continue

        paths = set()
        for chain in record["graph_chains"]:
            # Only an unmentioned compiler may be omitted. Skipping an interior
            # step would manufacture a direct link between its neighbours.
            steps = tuple(step[0] for step in reversed(chain))
            if steps and steps[0] not in ids:
                steps = steps[1:]
            paths.add(steps)
        if any(len(p) < 2 or len(p) != len(set(p)) for p in paths) or set().union(*paths) != set(ids):
            skipped["incomplete_or_repeated_steps"] += 1
            continue

        adjacent = set(pairwise(ids))
        gold = {edge for chain in paths for edge in pairwise(chain)}
        # Any single ordering of distinct IDs has in- and out-degree at most one.
        splits = len({a for a, _ in gold}) < len(gold)
        merges = len({b for _, b in gold}) < len(gold)
        group = groups["single" if len(paths) == 1 else "multiple"]
        group.update(
            hadiths=1,
            exact_pairs=gold == adjacent,
            branching=splits or merges,
            missing=bool(gold - adjacent),
            extra=bool(adjacent - gold),
            tp=len(gold & adjacent),
            fp=len(adjacent - gold),
            fn=len(gold - adjacent),
        )
    if skipped["in_sample"] != len(excluded):
        raise ValueError("the corpus must contain the full evaluation sample")
    return {"records": len(seen), "excluded": skipped, **groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--order-control", type=Path, help="run only the Ifta ID control on the full corpus"
    )
    args = parser.parse_args()
    reference = scorer.load_jsonl(SAMPLE / "reference.jsonl")
    if args.order_control:
        with args.order_control.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
            handle.seek(0)
            result = order_control(map(json.loads, handle), set(reference))
        print(json.dumps({"sha256": digest, **result}, indent=2))
        return
    raw = read_jsonl(SAMPLE / "reference_chains.jsonl")
    chains = {row["hadith_id"]: row["chains"] for row in raw}
    if len(raw) != len(reference) or set(reference) != set(chains):
        raise ValueError("chain and mention references must cover the same hadiths once")
    rule = scorer.load_jsonl(RUNS / "rule/system_proposed.jsonl")
    print(
        json.dumps(
            {
                "bootstrap": {"unit": "hadith", "resamples": RESAMPLES, "seed": SEED},
                "reference": {
                    "hadiths": len(reference),
                    "multiple_terminals": sum(
                        len(terminals(names(reference[h]), reference_pairs(chains[h]))) > 1
                        for h in reference
                    ),
                },
                "runs": {name: evaluate(RUNS / name, reference, chains, rule) for name in CONDITIONS},
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
