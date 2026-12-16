from review_signals import confidence_bounds, omission_audit


def test_confidence_cutoff_ties_cannot_displace_lower_scores():
    records = [
        {"confidence": 0.8, "correct": True},
        {"confidence": 0.8, "correct": False},
        {"confidence": 0.7, "correct": False},
        {"confidence": 0.9, "correct": False},
        {"confidence": 0.8, "correct": False},
    ]
    assert confidence_bounds(records, 0) == [0, 0]
    assert confidence_bounds(records, 3) == [2, 3]
    assert confidence_bounds(records, 5) == [4, 4]


def test_omissions_count_hadiths_not_names_and_exclude_blocked_runs():
    names = ["زيد", "عمر", "سعيد"]
    reference = {"hit": names, "alarm": names[:1], "miss": names}
    rule = {"hit": names, "alarm": names, "miss": names[:1]}
    validated = {h: names[:1] for h in reference}
    runs = [{"hadith_id": h, "committed": True} for h in reference]
    runs.append({"hadith_id": "blocked", "committed": False})
    assert omission_audit(reference, rule, validated, runs) == {
        "committed": 3, "exact_ordered_lists": 1, "missing_reference_mention": 2,
        "flagged": 2, "flagged_and_missing": 1, "flagged_without_missing": 1,
        "expected_missing_if_uniform_sample": 4 / 3,
        "unflagged_and_missing": 1,
    }
