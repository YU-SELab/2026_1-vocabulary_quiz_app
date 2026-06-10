import random

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    MistakeTracker,
    score_with_time_bonus,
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


def test_tracker_add_and_reduce() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    t.add(apple)
    t.add(apple)              # 두 번 틀림 → 오답 횟수 2
    assert t.count_of(apple) == 2
    t.reduce(apple)           # 한 번 맞힘 → 1
    assert t.count_of(apple) == 1
    t.reduce(apple)           # 또 맞힘 → 0 → 목록에서 제거
    assert t.count_of(apple) == 0
    assert t.size() == 0


def test_tracker_pick_empty_raises() -> None:
    t = MistakeTracker()
    try:
        t.pick(random.Random())
    except ValueError as exc:
        assert "empty" in str(exc)
    else:
        raise AssertionError("Expected ValueError when nothing to review")


def test_tracker_weighted_pick_favors_high_count() -> None:
    heavy = Word(term="heavy", meaning="무거움")
    light = Word(term="light", meaning="가벼움")
    t = MistakeTracker()
    for _ in range(10):
        t.add(heavy)
    t.add(light)

    rng = random.Random(42)
    counts = {"heavy": 0, "light": 0}
    for _ in range(1000):
        counts[t.pick(rng).term] += 1
    assert counts["heavy"] > counts["light"] * 3


def test_score_wrong_is_zero() -> None:
    assert score_with_time_bonus(False, 9) == 0


def test_score_correct_with_bonus() -> None:
    assert score_with_time_bonus(True, 7) == 24   # 10 + 7*2
    assert score_with_time_bonus(True, 0) == 10   # 막판에 맞힘


def test_score_negative_seconds_clamped() -> None:
    assert score_with_time_bonus(True, -5) == 10  # 음수여도 안 깎임


def test_score_custom_rule() -> None:
    assert score_with_time_bonus(True, 5, base=20, bonus_per_second=3) == 35
