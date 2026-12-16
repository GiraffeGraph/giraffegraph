import json

import pytest

import chain_links as links


def test_parallel_paths_share_a_tail_without_an_edge_across_the_boundary():
    assert links.reference_pairs([["حسن", "زيد", "عمر"], ["بكر", "زَيْد", "عمر"]]) == {
        ("حسن", "زيد"),
        ("بكر", "زيد"),
        ("زيد", "عمر"),
    }


def test_correct_names_in_order_do_not_guarantee_the_right_links():
    mentions = ["Ali", "Veli", "Zeynep", "Hasan"]
    gold = links.reference_pairs([["Ali", "Veli", "Hasan"], ["Ali", "Zeynep", "Hasan"]])
    score = links.compare(mentions, gold, mentions, gold, "M1")
    assert score["ordered"] and score["exact"]
    assert (score["matched"], score["adjacent_matched"], score["adjacent"]) == (4, 2, 3)
    reverse = links.compare(mentions, gold, mentions, {("Veli", "Ali")}, "M1")
    assert reverse["ordered"] and reverse["matched"] == 0
    assert not reverse["exact"] and reverse["missing_with_both_names"]


def test_ambiguous_surface_form_cannot_cover_two_teachers():
    refs = ["بكر", "سعيد بن زيد", "سعيد بن عمر"]
    gold = {(refs[0], refs[1]), (refs[0], refs[2])}
    mentions = ["بكر", "سعيد"]
    for criterion, hits in [("M1", 0), ("M2", 1)]:
        score = links.compare(refs, gold, mentions, {tuple(mentions)}, criterion)
        assert score["matched"] == hits
        assert score["missing"] and not score["missing_with_both_names"]


def test_repeated_mentions_count_in_order_but_shared_pairs_count_only_once():
    names = ["حسن", "زيد", "حسن", "زيد"]
    pairs = {("حسن", "زيد")}
    row = links.compare(names, pairs, names[:2], pairs, "M1")
    assert row["exact"] and not row["ordered"]
    assert links.paired_f1_interval([row]) == [0, 0]


def test_endpoint_cannot_silently_vanish():
    with pytest.raises(ValueError, match="absent"):
        links.compare(["a"], set(), ["a"], {("a", "b")}, "M1")
    with pytest.raises(ValueError, match="blank"):
        links.reference_pairs([["a", " ", "b"]])


def test_valid_parallel_endings_can_trigger_review_and_ties_are_bounded():
    names = ["a", "b", "c"]
    pairs = {("a", "b"), ("a", "c")}
    assert links.terminals(names, pairs) == {"b", "c"}
    assert links.terminals(names, {("a", "b")}) == {"b", "c"}
    rows = [
        dict(
            links.compare(names, pairs, names, output, "M1"),
            terminals=len(links.terminals(names, output)),
            deficit=2 - len(output),
            negative_confidence=-0.9,
            name_alert=False,
        )
        for output in (pairs, {("a", "b"), ("b", "c")})
    ]
    result = links.review_summary(rows)
    assert result["flagged"] == 1 and result["flagged_missing"] == 0
    assert result["by_deficit"] == {"min": 0, "expected": 0.5, "max": 1}
    assert result["by_lowest_link_confidence"] == result["by_deficit"]
    assert links.review_summary([])["flagged"] == 0


def test_archive_keeps_shared_positions_and_excludes_blocked_and_rejected(tmp_path):
    names = ["a", "b", "c"]
    refs = {"ok": names, "blocked": names}
    runs = [{"hadith_id": h, "committed": h == "ok"} for h in refs]
    (tmp_path / "run_report.json").write_text(json.dumps({"per_hadith": runs}))
    (tmp_path / "system_validated.jsonl").write_text(json.dumps({"hadith_id": "ok", "mentions": names}))
    rows = [
        dict(
            kind="relation",
            type="NARRATED_FROM",
            status=state,
            hadith_id="ok",
            from_name="a",
            to_name=target,
            confidence=0.8,
            properties=dict(hadith_ref="ok", chain_no=0, position=0),
        )
        for state, target in [("validated", "b"), ("validated", "c"), ("rejected", "a")]
    ]
    (tmp_path / "candidates.jsonl").write_text("\n".join(map(json.dumps, rows)))
    result = links.evaluate(tmp_path, refs, {"ok": [["a", "b"], ["a", "c"]]}, refs)
    assert result["committed"] == result["shared_positions"] == 1
    assert result["links_by_position_and_endpoints"] == 2
    assert result["M1"]["single"] == {"hadiths": 0}
    assert result["M1"]["multiple"]["exact_pairs"] == 1
    repeated = links.evaluate(tmp_path, refs, {"ok": [names, names]}, refs)
    assert repeated["M1"]["multiple"] == {"hadiths": 0}
    assert repeated["M1"]["review"]["additional_to_name_alerts"]["missing_despite_order"] == 1
    flagged = links.evaluate(tmp_path, refs, {"ok": [names]}, {"ok": names + ["d"]})
    assert flagged["M1"]["review"]["additional_to_name_alerts"]["hadiths"] == 0


def record(index, ids, *chains):
    return {
        "coll": "book",
        "main_id": index,
        "names": [["", "", i] for i in ids],
        "graph_chains": [[[i, ""] for i in chain] for chain in chains],
    }


def test_id_control_orients_paths_omits_compiler_and_deduplicates_paths():
    records = [
        record(1, [3, 4], [4, 3]),
        record(2, [3, 4], [4, 3, 99], [4, 3, 99]),
        record(3, [3, 4, 5], [5, 3], [5, 4]),
        record(4, [3, 4, 5], [4, 3], [5, 3]),
        record(5, [3, 4], [4, 88, 3, 99]),
        record(6, [2, 3], [3, 2]),
        record(7, [3, 3], [3, 3]),
    ]
    out = links.order_control(records, {"book:ifta-1"})
    assert out["single"]["exact_pairs"] == out["single"]["hadiths"] == 1
    assert out["multiple"]["branching"] == 2
    assert out["multiple"]["exact_pairs"] == 0
    assert out["multiple"]["tp"] == out["multiple"]["fp"] == out["multiple"]["fn"] == 2
    assert out["excluded"]["incomplete_or_repeated_steps"] == 1
    assert out["excluded"]["placeholder_or_repeated_id"] == 2


def test_id_control_rejects_overlapping_or_missing_coverage():
    row = record(1, [3, 4], [4, 3])
    with pytest.raises(ValueError, match="duplicate"):
        links.order_control([row, row], set())
    with pytest.raises(ValueError, match="full evaluation sample"):
        links.order_control([row], {"book:ifta-2"})
