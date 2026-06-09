import random

from vocabulary_quiz_app.quiz_logic import Word, add_wrong_word, check_answer, draw_word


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


def test_add_wrong_word_appends_new_word() -> None:
    wrong: list[Word] = []
    word = Word(term="apple", meaning="사과")
    add_wrong_word(wrong, word)
    assert wrong == [word]


def test_add_wrong_word_ignores_duplicate() -> None:
    word = Word(term="apple", meaning="사과")
    wrong = [word]
    add_wrong_word(wrong, word)
    assert wrong == [word]


def test_add_wrong_word_preserves_insertion_order_without_duplicates() -> None:
    w1 = Word(term="apple", meaning="사과")
    w2 = Word(term="book", meaning="책")
    wrong: list[Word] = []
    add_wrong_word(wrong, w1)
    add_wrong_word(wrong, w2)
    add_wrong_word(wrong, w1)
    assert wrong == [w1, w2]
