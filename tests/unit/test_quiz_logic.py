import random

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    format_seconds,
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


def test_format_seconds_for_review_status() -> None:
    assert format_seconds(0) == "0초"
    assert format_seconds(30) == "30초"
    assert format_seconds(60) == "1분"
    assert format_seconds(75) == "1분 15초"
    assert format_seconds(3600) == "1시간"
    assert format_seconds(3660) == "1시간 1분"
    assert format_seconds(-5) == "0초"


def test_tracker_add_and_reduce_keeps_old_api_compatible() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    t.add(apple, now=1000.0)
    t.add(apple, now=1000.0)  # 두 번 틀림 → 오답 횟수 2
    assert t.count_of(apple) == 2
    assert t.counts[apple] == 2

    t.reduce(apple)  # 기존 API: 한 번 감소 → 1
    assert t.count_of(apple) == 1
    t.reduce(apple)  # 또 감소 → 0 → 목록에서 제거
    assert t.count_of(apple) == 0
    assert t.size() == 0


def test_tracker_mark_wrong_schedules_first_review() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    now = 1000.0

    interval = t.mark_wrong(apple, now=now)

    assert interval == 30
    assert t.size() == 1
    assert t.pending_size(now=now) == 1
    assert t.due_size(now=now) == 0
    assert t.next_due_in_seconds(now=now) == 30
    assert t.due_size(now=now + 29.9) == 0
    assert t.due_size(now=now + 30) == 1
    assert t.due_words(now=now + 30) == [apple]


def test_tracker_repeated_wrong_uses_longer_intervals_and_resets_streak() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    now = 1000.0

    assert t.mark_wrong(apple, now=now) == 30
    assert t.mark_correct(apple, now=now + 30) == 60
    assert t.correct_streak_of(apple) == 1

    # 복습에서 다시 틀리면 연속 정답이 깨지고, 오답 횟수 기준 간격으로 재예약된다.
    assert t.mark_wrong(apple, now=now + 90) == 30
    assert t.correct_streak_of(apple) == 0
    assert t.count_of(apple) == 1
    assert t.next_due_in_seconds(now=now + 90) == 30

    # 같은 단어를 여러 번 틀리면 30초 → 60초 → 180초 순서로 간격이 늘어난다.
    assert t.mark_wrong(apple, now=now + 120) == 60
    assert t.mark_wrong(apple, now=now + 180) == 180


def test_tracker_pick_due_only_returns_words_whose_review_time_has_arrived() -> None:
    apple = Word(term="apple", meaning="사과")
    banana = Word(term="banana", meaning="바나나")
    t = MistakeTracker()
    now = 1000.0

    t.mark_wrong(apple, now=now)          # due: 1030
    t.mark_wrong(banana, now=now + 10)    # due: 1040

    assert t.pick_due(random.Random(1), now=now + 30) == apple

    try:
        t.pick_due(random.Random(1), now=now + 20)
    except ValueError as exc:
        assert "due" in str(exc)
    else:
        raise AssertionError("Expected ValueError when no due mistake words")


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
        t.add(heavy, now=1000.0)
    t.add(light, now=1000.0)

    rng = random.Random(42)
    counts = {"heavy": 0, "light": 0}
    for _ in range(1000):
        counts[t.pick(rng).term] += 1
    assert counts["heavy"] > counts["light"] * 2


def test_tracker_mark_correct_extends_interval_and_master_removes_word() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    now = 1000.0

    t.mark_wrong(apple, now=now)

    assert t.mark_correct(apple, now=now + 30) == 60
    assert t.correct_streak_of(apple) == 1
    assert t.count_of(apple) == 0
    assert t.due_size(now=now + 89) == 0
    assert t.due_size(now=now + 90) == 1

    assert t.mark_correct(apple, now=now + 90) == 180
    assert t.correct_streak_of(apple) == 2
    assert t.size() == 1

    assert t.mark_correct(apple, now=now + 270) == 0
    assert t.size() == 0
    assert t.count_of(apple) == 0
    assert t.correct_streak_of(apple) == 0


def test_tracker_mark_correct_unknown_word_returns_none() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    assert t.mark_correct(apple, now=1000.0) is None


def test_tracker_summary_shows_due_and_pending_reviews() -> None:
    apple = Word(term="apple", meaning="사과")
    t = MistakeTracker()
    now = 1000.0

    assert t.summary(now=now) == "없음"
    t.mark_wrong(apple, now=now)

    pending_summary = t.summary(now=now)
    assert "apple×1" in pending_summary
    assert "숙련 0/3" in pending_summary
    assert "30초 후" in pending_summary

    due_summary = t.summary(now=now + 30)
    assert "지금 복습" in due_summary


def test_score_wrong_is_zero() -> None:
    assert score_with_time_bonus(False, 9) == 0


def test_score_correct_with_bonus() -> None:
    assert score_with_time_bonus(True, 7) == 24  # 10 + 7*2
    assert score_with_time_bonus(True, 0) == 10  # 막판에 맞힘


def test_score_negative_seconds_clamped() -> None:
    assert score_with_time_bonus(True, -5) == 10  # 음수여도 안 깎임


def test_score_custom_rule() -> None:
    assert score_with_time_bonus(True, 5, base=20, bonus_per_second=3) == 35
