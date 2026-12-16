"""Offline audit of unreviewed identity reuses after a ledger replay."""

import argparse
import json
import random
import statistics
from collections import Counter, defaultdict

import identity_ledger as il


def specific_answer(ledger, keys, used_level):
    """Look up the most specific reviewed context strictly below the original scope."""
    for level in range(len(keys) - 1, used_level, -1):
        answer = ledger.tables[level].get(keys[level])
        if answer is not None:
            return answer
    return None


def expected_hits(scores, errors, budget):
    """Review the highest scores, breaking ties uniformly without using labels."""
    if not budget:
        return 0.0
    counts = Counter(scores)
    hits = Counter(scores[i] for i in errors)
    expected = 0
    for score in sorted(counts, reverse=True):
        take = min(counts[score], budget)
        expected += hits[score] * take / counts[score]
        budget -= take
        if not budget:
            break
    return round(expected, 3)


def grouped_review(groups, truth, errors, hits, budget):
    """One independent, label-perfect second opinion on the first flagged use per group."""
    fixed = new = 0
    for positions in groups.values():
        answer = truth[positions[0]]
        for i in positions:
            if i in errors:
                fixed += answer == truth[i]
            else:
                new += answer != truth[i]
    return {
        "questions": len(groups),
        "fixed": fixed,
        "new_errors": new,
        "review_singly_expected": round(len(groups) * hits / budget, 3) if budget else 0.0,
    }


def audit(documents, ledger, reuses):
    # Selection can see the completed ledger and the text, never the hidden identity.
    proposed = {}
    by_pair = defaultdict(list)
    by_triple = defaultdict(list)
    student_conflicts = set()
    sources = []
    narrowed = []
    for i, use in enumerate(reuses):
        names = [name for name, _ in documents[use.document]]
        keys = il.context_keys(names, use.position)
        sources.append((use.level, keys[use.level]))
        narrowed.append(ledger.level.get(keys[0], 0) > use.level)
        student_answer = ledger.tables[1].get(keys[1])
        if use.level == 0 and student_answer is not None and student_answer != use.person:
            student_conflicts.add(i)
        answer = specific_answer(ledger, keys, use.level)
        if answer is not None and answer != use.person:
            proposed[i] = answer
            by_pair[keys[1]].append(i)
            by_triple[keys[2]].append(i)

    truth = [documents[u.document][u.position][1] for u in reuses]
    errors = {i for i, u in enumerate(reuses) if u.person != truth[i]}
    affected = defaultdict(set)
    for i in errors:
        affected[sources[i]].add(reuses[i].document)
    counts = Counter(sources)
    budget = len(proposed)
    hits = len(errors.intersection(proposed))
    fixes = sum(person == truth[i] for i, person in proposed.items())
    introduced = budget - hits
    return {
        "reuses": len(reuses),
        "silent_errors": len(errors),
        "keys_used": len(counts),
        "keys_with_errors": len(affected),
        "keys_affecting_multiple_documents": sum(len(docs) > 1 for docs in affected.values()),
        "max_documents_with_error_per_key": max(map(len, affected.values()), default=0),
        "review_budget": budget,
        "random_expected": round(budget * len(errors) / len(reuses), 3) if reuses else 0.0,
        "most_reused_expected": expected_hits([counts[k] for k in sources], errors, budget),
        "narrowed_expected": expected_hits(narrowed, errors, budget),
        "student_budget": len(student_conflicts),
        "student_hits": len(errors & student_conflicts),
        "conflict_hits": hits,
        "automatic_fixes": fixes,
        "automatic_new_errors": introduced,
        "automatic_errors_remaining": len(errors) - fixes + introduced,
        "by_pair": grouped_review(by_pair, truth, errors, hits, budget),
        "by_triple": grouped_review(by_triple, truth, errors, hits, budget),
    }


def experiment(documents, people, seed, *, reviewer_error=0.0, confusable=None):
    order = il.shuffled(documents, seed)
    reuses = []
    ledger, tally = il.replay(
        order, people, il.Policy(guard=True), random.Random(1000 + seed), tally=il.Tally(),
        reviewer_error=reviewer_error, confusable=confusable, reuses=reuses,
    )
    report = audit(order, ledger, reuses)
    assert report["reuses"] + tally.questions == tally.mentions
    assert report["silent_errors"] == tally.silent_wrong
    return dict(seed=seed, questions=tally.questions, reviewer_wrong=tally.reviewer_wrong, **report)


def evaluate(documents, people):
    # Keep one document per sequence of written names, with no identity-based selection.
    distinct = {}
    for doc in documents:
        distinct.setdefault(tuple(name for name, _ in doc), doc)
    unique = list(distinct.values())
    confusable = il.confusable_people(documents)
    return {
        "documents": len(documents),
        "mentions": sum(map(len, documents)),
        "runs": [experiment(documents, people, seed) for seed in range(5)],
        "unique_documents": len(unique),
        "unique_mentions": sum(map(len, unique)),
        "deduplicated": [experiment(unique, people, seed) for seed in range(5)],
        "noisy": [
            experiment(documents, people, seed, reviewer_error=0.05, confusable=confusable)
            for seed in range(5)
        ],
    }


def small_sample(hadiths_path, reference_path, people):
    with open(reference_path, encoding="utf-8") as handle:
        ids = [json.loads(line)["hadith_id"] for line in handle]
    requested = set(ids)
    selected = {}
    with open(hadiths_path, encoding="utf-8") as handle:
        for row in map(json.loads, handle):
            key = f"{row['coll']}:ifta-{row['main_id']}"
            if key in requested:
                selected[key] = il.ifta_mentions(row)
    documents = [selected[key] for key in ids]
    runs = [experiment(documents, people, seed) for seed in range(100)]
    return {
        "documents": len(documents),
        "mentions": sum(map(len, documents)),
        "orders": len(runs),
        "budget_histogram": dict(sorted(Counter(r["review_budget"] for r in runs).items())),
        "means": {
            key: statistics.mean(r[key] for r in runs)
            for key in ("questions", "silent_errors", "review_budget", "conflict_hits")
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ar-sanad", nargs=2, required=True, metavar=("CHAINS", "NARRATORS"))
    parser.add_argument("--ifta", nargs=3, metavar=("HADITHS", "NARRATORS", "REFERENCE"))
    args = parser.parse_args()
    books, people = il.load_ar_sanad(*args.ar_sanad)
    results = {"ar_sanad": evaluate(books["all"], people)}
    if args.ifta:
        hadiths, narrators, reference = args.ifta
        books, people = il.load_ifta(hadiths, narrators)
        results["ifta"] = evaluate([doc for docs in books.values() for doc in docs], people)
        results["ifta_sample"] = small_sample(hadiths, reference, people)
    print(json.dumps(results, indent=2))
