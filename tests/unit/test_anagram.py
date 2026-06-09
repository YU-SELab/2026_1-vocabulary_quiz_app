import random

from vocabulary_quiz_app.anagram import is_anagram, is_correct, scramble


def test_is_anagram_true_for_permutation() -> None:
    assert is_anagram("apple", "papel")


def test_is_anagram_false_for_different_letters() -> None:
    assert not is_anagram("apple", "apples")
    assert not is_anagram("abc", "abd")


def test_scramble_is_anagram_of_original() -> None:
    rng = random.Random(0)
    for term in ["apple", "book", "summer", "school"]:
        assert is_anagram(term, scramble(term, rng))


def test_scramble_differs_from_original_when_possible() -> None:
    rng = random.Random(1)
    for term in ["apple", "book", "door", "water", "ab"]:
        assert scramble(term, rng) != term


def test_scramble_two_letters_always_swaps() -> None:
    assert scramble("ab", random.Random(0)) == "ba"


def test_scramble_single_letter_returns_same() -> None:
    assert scramble("a", random.Random(0)) == "a"


def test_scramble_empty_string_returns_same() -> None:
    assert scramble("", random.Random(0)) == ""


def test_scramble_all_identical_letters_returns_same() -> None:
    assert scramble("aaa", random.Random(0)) == "aaa"


def test_scramble_preserves_length() -> None:
    assert len(scramble("flower", random.Random(2))) == len("flower")


def test_scramble_uses_default_rng_when_none() -> None:
    assert is_anagram("apple", scramble("apple"))


def test_is_correct_exact_match() -> None:
    assert is_correct("apple", "apple")


def test_is_correct_normalizes_case_and_space() -> None:
    assert is_correct("apple", "  APPLE ")


def test_is_correct_rejects_wrong_answer() -> None:
    assert not is_correct("apple", "aple")
    assert not is_correct("apple", "사과")
