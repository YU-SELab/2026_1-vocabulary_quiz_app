import random

import pytest

from vocabulary_quiz_app.quiz_logic import Word
from vocabulary_quiz_app.srs import (
    DEFAULT_EASINESS,
    MIN_EASINESS,
    SECONDS_PER_DAY,
    ReviewState,
    Scheduler,
    grade_answer,
    select_next_word,
    update_state,
)

NOW = 0.0


def days(n: float) -> float:
    return n * SECONDS_PER_DAY


def test_grade_answer_correct_is_perfect() -> None:
    assert grade_answer(True) == 5


def test_grade_answer_correct_with_hesitation() -> None:
    assert grade_answer(True, hesitated=True) == 4


def test_grade_answer_incorrect_resets_below_threshold() -> None:
    assert grade_answer(False) == 2


def test_perfect_answer_increases_easiness() -> None:
    state = update_state(ReviewState(), quality=5, now=NOW)
    assert state.easiness == pytest.approx(2.6)


def test_quality_four_keeps_easiness_unchanged() -> None:
    state = update_state(ReviewState(), quality=4, now=NOW)
    assert state.easiness == pytest.approx(DEFAULT_EASINESS)


def test_quality_three_decreases_easiness() -> None:
    state = update_state(ReviewState(), quality=3, now=NOW)
    assert state.easiness == pytest.approx(2.36)


def test_easiness_never_drops_below_floor() -> None:
    state = ReviewState(easiness=MIN_EASINESS)
    for _ in range(10):
        state = update_state(state, quality=0, now=NOW)
        assert state.easiness >= MIN_EASINESS
    assert state.easiness == pytest.approx(MIN_EASINESS)


def test_interval_progression_first_three_reps() -> None:
    state = ReviewState()

    state = update_state(state, quality=5, now=NOW)
    assert state.repetitions == 1
    assert state.interval == 1

    state = update_state(state, quality=5, now=NOW)
    assert state.repetitions == 2
    assert state.interval == 6

    state = update_state(state, quality=5, now=NOW)
    assert state.repetitions == 3
    assert state.interval == 16


def test_due_is_now_plus_interval_in_days() -> None:
    state = update_state(ReviewState(), quality=5, now=NOW)
    assert state.due == pytest.approx(NOW + days(1))

    later = days(100)
    state = update_state(ReviewState(repetitions=1, interval=6), quality=5, now=later)
    assert state.due == pytest.approx(later + days(6))


def test_wrong_answer_resets_repetitions_and_interval() -> None:
    state = ReviewState(repetitions=5, interval=40, easiness=2.8)
    state = update_state(state, quality=grade_answer(False), now=NOW)
    assert state.repetitions == 0
    assert state.interval == 1
    assert state.due == pytest.approx(NOW + days(1))
    assert state.easiness == pytest.approx(2.48)


def test_wrong_answer_then_correct_restarts_progression() -> None:
    state = ReviewState(repetitions=4, interval=30)
    state = update_state(state, quality=2, now=NOW)
    state = update_state(state, quality=5, now=NOW)
    assert state.repetitions == 1
    assert state.interval == 1


@pytest.mark.parametrize("quality", [-1, 6, 100])
def test_quality_out_of_range_raises(quality: int) -> None:
    with pytest.raises(ValueError):
        update_state(ReviewState(), quality=quality, now=NOW)


@pytest.mark.parametrize("quality", [0, 1, 2, 3, 4, 5])
def test_all_valid_qualities_accepted(quality: int) -> None:
    update_state(ReviewState(), quality=quality, now=NOW)


def test_update_state_does_not_mutate_input() -> None:
    original = ReviewState()
    update_state(original, quality=5, now=NOW)
    assert original == ReviewState()


A = Word(term="a", meaning="A")
B = Word(term="b", meaning="B")
C = Word(term="c", meaning="C")


def test_select_raises_on_empty_word_list() -> None:
    with pytest.raises(ValueError, match="empty"):
        select_next_word([], {}, NOW)


def test_select_prefers_most_overdue_due_word() -> None:
    states = {
        "a": ReviewState(due=days(5)),
        "b": ReviewState(due=days(-3)),
        "c": ReviewState(due=days(-1)),
    }
    assert select_next_word([A, B, C], states, NOW) == B


def test_new_word_is_always_due_first() -> None:
    states = {"a": ReviewState(due=days(10))}
    assert select_next_word([A, B], states, NOW) == B


def test_select_falls_back_to_soonest_when_none_due() -> None:
    states = {
        "a": ReviewState(due=days(10)),
        "b": ReviewState(due=days(2)),
        "c": ReviewState(due=days(7)),
    }
    assert select_next_word([A, B, C], states, NOW) == B


def test_select_breaks_ties_with_rng() -> None:
    states = {
        "a": ReviewState(due=days(-1)),
        "b": ReviewState(due=days(-1)),
        "c": ReviewState(due=days(-1)),
    }

    class FixedRng:
        def choice(self, seq):
            return seq[-1]

    chosen = select_next_word([A, B, C], states, NOW, FixedRng())
    assert chosen == C


def test_select_tie_break_only_among_most_overdue() -> None:
    states = {
        "a": ReviewState(due=days(5)),
        "b": ReviewState(due=days(-2)),
        "c": ReviewState(due=days(-2)),
    }

    class FixedRng:
        def choice(self, seq):
            assert A not in seq
            return seq[0]

    assert select_next_word([A, B, C], states, NOW, FixedRng()) in {B, C}


def test_scheduler_defaults_to_fresh_state() -> None:
    sched = Scheduler([A, B])
    assert sched.state_for(A) == ReviewState()


def test_scheduler_record_updates_state() -> None:
    sched = Scheduler([A, B], rng=random.Random(0))
    new_state = sched.record(A, grade_answer(True), now=NOW)
    assert new_state.repetitions == 1
    assert sched.state_for(A) == new_state
    assert sched.state_for(B) == ReviewState()


def test_scheduler_wrong_word_resurfaces_before_correct_word() -> None:
    sched = Scheduler([A, B], rng=random.Random(0))
    sched.record(A, grade_answer(False), now=NOW)
    sched.record(B, grade_answer(True), now=NOW)
    sched.record(B, grade_answer(True), now=days(1))
    assert sched.next_word(now=days(2)) == A


def test_scheduler_round_trip_export_import() -> None:
    sched = Scheduler([A, B], rng=random.Random(0))
    sched.record(A, grade_answer(True), now=NOW)
    sched.record(B, grade_answer(False), now=NOW)

    restored = Scheduler.from_export([A, B], sched.export_states())
    assert restored.state_for(A) == sched.state_for(A)
    assert restored.state_for(B) == sched.state_for(B)


def test_review_state_dict_round_trip() -> None:
    state = ReviewState(repetitions=3, interval=16, easiness=2.7, due=days(16))
    assert ReviewState.from_dict(state.as_dict()) == state


def test_is_due_boundary() -> None:
    state = ReviewState(due=NOW)
    assert state.is_due(NOW)
    assert not state.is_due(NOW - 1)
    assert state.is_due(NOW + 1)
