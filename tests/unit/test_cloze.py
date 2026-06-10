import random

from vocabulary_quiz_app.cloze import BLANK, default_hidden, is_correct, mask_word


def test_mask_hides_exact_count() -> None:
    masked = mask_word("apple", 2, random.Random(0))
    assert masked.count(BLANK) == 2


def test_mask_preserves_length() -> None:
    masked = mask_word("flower", 3, random.Random(1))
    assert len(masked) == len("flower")


def test_mask_revealed_letters_match_original() -> None:
    term = "school"
    masked = mask_word(term, 3, random.Random(2))
    for i, ch in enumerate(masked):
        if ch != BLANK:
            assert ch == term[i]


def test_mask_zero_hidden_returns_term() -> None:
    assert mask_word("apple", 0, random.Random(0)) == "apple"


def test_mask_negative_hidden_returns_term() -> None:
    assert mask_word("apple", -3, random.Random(0)) == "apple"


def test_mask_hidden_clamped_to_length() -> None:
    masked = mask_word("door", 99, random.Random(0))
    assert masked == BLANK * len("door")


def test_mask_full_hide_all_blanks() -> None:
    masked = mask_word("water", 5, random.Random(0))
    assert masked == BLANK * 5


def test_mask_empty_string() -> None:
    assert mask_word("", 3, random.Random(0)) == ""


def test_mask_uses_default_rng_when_none() -> None:
    masked = mask_word("summer", 2)
    assert masked.count(BLANK) == 2
    assert len(masked) == len("summer")


def test_default_hidden_is_about_half() -> None:
    assert default_hidden("apple") == 2
    assert default_hidden("flower") == 3


def test_default_hidden_at_least_one() -> None:
    assert default_hidden("a") == 1
    assert default_hidden("") == 1


def test_is_correct_exact_match() -> None:
    assert is_correct("apple", "apple")


def test_is_correct_normalizes_case_and_space() -> None:
    assert is_correct("apple", "  APPLE ")


def test_is_correct_rejects_wrong_answer() -> None:
    assert not is_correct("apple", "appl")
    assert not is_correct("apple", "사과")
