import random

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    generate_choices,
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


class StubChoiceRng:
    def sample(self, population, k):
        return list(population[:k])

    def shuffle(self, seq):
        pass


def test_generate_choices_includes_correct_meaning_and_respects_count() -> None:
    word = Word(term="apple", meaning="사과")
    pool = [
        word,
        Word(term="tree", meaning="나무"),
        Word(term="river", meaning="강"),
        Word(term="mountain", meaning="산"),
        Word(term="cloud", meaning="구름"),
    ]

    choices = generate_choices(word, pool, count=4, rng=StubChoiceRng())

    assert choices == ["사과", "나무", "강", "산"]


def test_generate_choices_limits_to_available_distinct_meanings() -> None:
    word = Word(term="apple", meaning="사과")
    pool = [word, Word(term="fruit", meaning="과일")]

    choices = generate_choices(word, pool, count=4, rng=StubChoiceRng())

    assert len(choices) == 2
    assert set(choices) == {"사과", "과일"}


def test_generate_choices_deduplicates_distractor_meanings() -> None:
    word = Word(term="apple", meaning="사과")
    pool = [
        word,
        Word(term="tree", meaning="나무"),
        Word(term="lumber", meaning="나무"),
        Word(term="river", meaning="강"),
    ]

    choices = generate_choices(word, pool, count=4, rng=StubChoiceRng())

    assert sorted(choices) == ["강", "나무", "사과"]


def test_generate_choices_always_includes_correct_meaning_with_real_rng() -> None:
    word = Word(term="apple", meaning="사과")
    pool = [
        word,
        Word(term="tree", meaning="나무"),
        Word(term="river", meaning="강"),
        Word(term="mountain", meaning="산"),
    ]

    for seed in range(20):
        choices = generate_choices(word, pool, rng=random.Random(seed))
        assert "사과" in choices
        assert len(choices) == len(set(choices))
