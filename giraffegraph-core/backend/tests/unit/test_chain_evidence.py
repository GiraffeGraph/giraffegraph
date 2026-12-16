from app.domain.exploration.chains import locate_evidence
from app.domain.extraction.entities import EvidenceRef
from app.domain.ingestion.entities import Segment

# The same vowel and shadda can be stored in either order.
SOURCE = "الر\u0651\u064eحمن"
QUOTE = "الر\u064e\u0651حمن"


def locate(text: str, quote: str) -> tuple[int | None, int | None]:
    segment = Segment(segment_id="s", source_unit_id="h", segment_order=1, text=text)
    evidence = locate_evidence(
        EvidenceRef(segment_id="s", quote=quote),
        segment=segment,
        raw_content=f"ح {text}",
    )
    assert evidence.quote == quote
    return evidence.source_start_offset, evidence.source_end_offset


def test_reordered_marks_point_to_the_original_source_slice() -> None:
    text = f"عن {SOURCE} ثم"
    start, end = locate(text, QUOTE)
    assert start == len("ح عن ")
    assert end == start + len(SOURCE)
    assert f"ح {text}"[start:end] == SOURCE


def test_ambiguous_normalised_quote_has_no_guessed_location() -> None:
    assert locate(f"{SOURCE} ثم {SOURCE}", QUOTE) == (None, None)


def test_different_vowels_are_not_equivalent() -> None:
    assert locate(SOURCE, QUOTE.replace("\u064e", "\u064f")) == (None, None)


def test_normalisation_cannot_shift_a_source_offset() -> None:
    assert locate(f"ا\u0654 {SOURCE}", QUOTE) == (None, None)
