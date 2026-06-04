import random

from vocabulary_quiz_app.data import WORDS
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, make_choices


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


def test_make_choices_includes_correct_meaning() -> None:
    choices = make_choices(WORDS[0], WORDS, count=4, rng=random.Random(0))
    assert WORDS[0].meaning in choices


def test_make_choices_has_no_duplicates() -> None:
    choices = make_choices(WORDS[0], WORDS, count=4, rng=random.Random(0))
    assert len(choices) == 4
    assert len(choices) == len(set(choices))


def test_make_choices_distractors_come_from_other_words() -> None:
    choices = make_choices(WORDS[0], WORDS, count=4, rng=random.Random(0))
    other_meanings = {word.meaning for word in WORDS if word is not WORDS[0]}
    for choice in choices:
        if choice != WORDS[0].meaning:
            assert choice in other_meanings
