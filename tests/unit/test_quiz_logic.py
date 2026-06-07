import random

from vocabulary_quiz_app.quiz_logic import (
    Word,
    available_categories,
    check_answer,
    draw_word,
    filter_words,
)


def test_check_answer_normalized() -> None:
    word = Word(term="apple", meaning="사과")
    assert check_answer(word, "사과")
    assert check_answer(word, "  사과 ")
    assert not check_answer(word, "apple")


def test_draw_word_uses_rng_choice() -> None:
    words = [Word(term="a", meaning="A"), Word(term="b", meaning="B")]

    class FixedRng:
        def choice(self, seq):
            return seq[0]

    assert draw_word(words, FixedRng()) == words[0]


def test_draw_word_empty_list_raises() -> None:
    try:
        draw_word([], random.Random())
    except ValueError as exc:
        assert "empty" in str(exc)
    else:
        raise AssertionError("Expected ValueError for empty word list")


def _sample_words() -> list[Word]:
    return [
        Word(term="apple", meaning="사과", category="음식", level="초급"),
        Word(term="bridge", meaning="다리", category="사물", level="중급"),
        Word(term="philosophy", meaning="철학", category="학문", level="고급"),
        Word(term="bread", meaning="빵", category="음식", level="초급"),
    ]


def test_available_categories_preserves_first_seen_order_without_duplicates() -> None:
    assert available_categories(_sample_words()) == ["음식", "사물", "학문"]


def test_filter_words_by_category_only() -> None:
    result = filter_words(_sample_words(), category="음식")
    assert [word.term for word in result] == ["apple", "bread"]


def test_filter_words_by_level_only() -> None:
    result = filter_words(_sample_words(), level="초급")
    assert [word.term for word in result] == ["apple", "bread"]


def test_filter_words_by_category_and_level() -> None:
    result = filter_words(_sample_words(), category="음식", level="초급")
    assert [word.term for word in result] == ["apple", "bread"]

    assert filter_words(_sample_words(), category="음식", level="고급") == []


def test_filter_words_without_filters_returns_all_words() -> None:
    words = _sample_words()
    assert filter_words(words) == words
