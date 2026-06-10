import random

from vocabulary_quiz_app.quiz_logic import (
    Word,
    WrongAnswerReview,
    check_answer,
    draw_word,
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


def test_wrong_answer_review_does_not_add_duplicates() -> None:
    review = WrongAnswerReview()
    word = Word(term="apple", meaning="사과")

    review.add(word)
    review.add(word)

    assert review.words == (word,)


def test_wrong_answer_review_removes_mastered_word() -> None:
    review = WrongAnswerReview()
    apple = Word(term="apple", meaning="사과")
    book = Word(term="book", meaning="책")
    review.add(apple)
    review.add(book)

    review.mark_mastered(apple)

    assert len(review) == 1
    assert review.words == (book,)


def test_wrong_answer_review_ignores_unknown_mastered_word() -> None:
    review = WrongAnswerReview()
    review.add(Word(term="apple", meaning="사과"))

    review.mark_mastered(Word(term="book", meaning="책"))

    assert len(review) == 1
