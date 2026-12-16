import random

import identity_ledger as il
import reuse_audit as audit


def test_guard_reopens_only_affected_reuses_and_leaves_replay_intact():
    docs = [
        [("Ali", 10), ("S", 1)],
        [("Veli", 20), ("S", 2)],
        [("Ali", 10), ("S", 1)],
        [("Veli", 20), ("S", 2)],
        [("Veli", 20), ("S", 2), ("Hasan", 30)],
        [("Veli", 20), ("S", 2)],
    ]
    # Only the last teacher reveals the incompatibility with the original identity.
    people = {1: (2, None), 2: (5, None), 30: (9, None)}
    policy = il.Policy(guard=True)
    reuses = []
    ledger, tally = il.replay(docs, people, policy, random.Random(0), reuses=reuses)
    assert (ledger, tally) == il.replay(docs, people, policy, random.Random(0))
    assert (tally.questions, tally.silent_wrong) == (5, 2)
    assert il.Reuse(1, 1, 0, 1) in reuses
    assert not any(r.document == 4 and r.position == 1 for r in reuses)
    assert il.Reuse(5, 1, 1, 2) in reuses

    result = audit.audit(docs, ledger, reuses)
    assert result["reuses"] == tally.mentions - tally.questions
    assert result["keys_affecting_multiple_documents"] == 1
    assert result["max_documents_with_error_per_key"] == 2
    assert result["review_budget"] == result["conflict_hits"] == 2
    assert result["by_pair"] == {
        "questions": 1, "fixed": 2, "new_errors": 0, "review_singly_expected": 1.0,
    }
    assert result["automatic_errors_remaining"] == 0


def test_more_specific_answer_wins_even_if_it_agrees_with_initial_decision():
    ledger = il.Ledger()
    ledger.record(il.context_keys(["A", "S", "Y"], 1), 2)
    keys = il.context_keys(["A", "S", "Z"], 1)
    ledger.record(keys, 1)
    assert audit.specific_answer(ledger, keys, 0) == 1
    assert audit.specific_answer(ledger, keys, 2) is None
    docs = [[("A", 9), ("S", 2), ("Z", 3)]]
    result = audit.audit(docs, ledger, [il.Reuse(0, 1, 0, 1)])
    assert result["review_budget"] == 0
    assert result["automatic_errors_remaining"] == 1


def test_hidden_labels_affect_scoring_but_not_selection_or_grouping():
    ledger = il.Ledger()
    ledger.record(il.context_keys(["A", "S"], 1), 2)
    trace = [il.Reuse(i, 1, 0, 1) for i in range(3)]

    def score(people):
        docs = [[("A", 9), ("S", person)] for person in people]
        return audit.audit(docs, ledger, trace)

    clean = score([2, 2, 2])
    mixed = score([2, 1, 3])
    assert clean["review_budget"] == mixed["review_budget"] == 3
    assert clean["by_triple"]["questions"] == mixed["by_triple"]["questions"] == 1
    assert mixed["conflict_hits"] == 2
    assert mixed["automatic_fixes"] == mixed["automatic_new_errors"] == 1
    assert mixed["automatic_errors_remaining"] == 2
    assert mixed["by_triple"]["new_errors"] == 1
    assert mixed["by_triple"]["fixed"] == 1


def test_full_context_can_prevent_an_incorrect_group_replacement():
    ledger = il.Ledger()
    ledger.record(il.context_keys(["A", "S"], 1), 2)
    docs = [[("A", 9), ("S", p), (teacher, 7)] for p, teacher in [(2, "X"), (1, "Y")]]
    result = audit.audit(docs, ledger, [il.Reuse(i, 1, 0, 1) for i in range(2)])
    assert result["by_pair"]["new_errors"] == 1
    assert result["by_triple"]["new_errors"] == 0
    assert result["by_triple"]["questions"] == 2


def test_expected_hits_count_partial_ties_and_an_empty_queue():
    assert audit.expected_hits([3, 2, 2, 1], {0, 2, 3}, 2) == 1.5
    assert audit.expected_hits([], set(), 0) == 0
    assert audit.audit([], il.Ledger(), [])["random_expected"] == 0


def test_small_sample_counts_only_requested_documents_and_excludes_placeholders(tmp_path):
    records = tmp_path / "ifta.jsonl"
    records.write_text(
        '{"coll":"x","main_id":1,"names":[["a","A",10],["s","S",2]]}\n'
        '{"coll":"x","main_id":2,"names":[["a","A",10]]}\n'
        '{"coll":"x","main_id":3,"names":[["b","B",11]]}\n'
    )
    sample = tmp_path / "sample.jsonl"
    sample.write_text('{"hadith_id":"x:ifta-2"}\n{"hadith_id":"x:ifta-1"}\n')
    result = audit.small_sample(records, sample, {})
    assert result["documents"] == result["mentions"] == 2
    assert result["budget_histogram"] == {0: 100}
    assert result["means"]["questions"] == 1
