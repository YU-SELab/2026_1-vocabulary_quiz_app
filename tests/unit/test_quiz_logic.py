import random

from vocabulary_quiz_app.quiz_logic import (
    Word,
    add_wrong_word,
    check_answer,
    draw_word,
    remove_wrong_word,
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


def test_add_wrong_word_without_duplicates() -> None:
    wrong_words: list[Word] = []
    word = Word(term="apple", meaning="사과")

    add_wrong_word(wrong_words, word)
    add_wrong_word(wrong_words, word)

    assert wrong_words == [word]


def test_remove_wrong_word_if_exists() -> None:
    word = Word(term="apple", meaning="사과")
    wrong_words = [word]

    remove_wrong_word(wrong_words, word)

    assert wrong_words == []
