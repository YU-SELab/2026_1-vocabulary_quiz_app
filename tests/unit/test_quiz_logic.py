import random

from vocabulary_quiz_app.quiz_logic import (
    Word, check_answer, draw_word, MistakeTracker,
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
    for _ in range(10):       # heavy는 10번 틀림 (가중치 10)
        t.add(heavy)
    t.add(light)              # light는 1번 (가중치 1)

    rng = random.Random(42)   # 시드 고정 → 결과 재현 가능
    counts = {"heavy": 0, "light": 0}
    for _ in range(1000):
        picked = t.pick(rng)
        counts[picked.term] += 1

    # 가중치가 10:1이므로 heavy가 light보다 훨씬 많이 뽑혀야 한다
    assert counts["heavy"] > counts["light"] * 3
