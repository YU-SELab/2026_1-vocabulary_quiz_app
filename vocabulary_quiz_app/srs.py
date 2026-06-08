from __future__ import annotations

import random

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace

from vocabulary_quiz_app.quiz_logic import Word

DEFAULT_EASINESS = 2.5
MIN_EASINESS = 1.3
MIN_QUALITY = 0
MAX_QUALITY = 5
PASS_THRESHOLD = 3
SECONDS_PER_DAY = 86_400


@dataclass(frozen=True)
class ReviewState:
    repetitions: int = 0
    interval: int = 0
    easiness: float = DEFAULT_EASINESS
    due: float = 0.0

    def is_due(self, now: float) -> bool:
        return self.due <= now

    def as_dict(self) -> dict[str, float]:
        return {
            "repetitions": self.repetitions,
            "interval": self.interval,
            "easiness": self.easiness,
            "due": self.due,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, float]) -> ReviewState:
        return cls(
            repetitions=int(data["repetitions"]),
            interval=int(data["interval"]),
            easiness=float(data["easiness"]),
            due=float(data["due"]),
        )


def grade_answer(correct: bool, *, hesitated: bool = False) -> int:
    if not correct:
        return 2
    return 4 if hesitated else 5


def _next_easiness(easiness: float, quality: int) -> float:
    updated = easiness + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    return max(MIN_EASINESS, updated)


def update_state(state: ReviewState, quality: int, now: float) -> ReviewState:
    if not MIN_QUALITY <= quality <= MAX_QUALITY:
        raise ValueError(
            f"quality must be in [{MIN_QUALITY}, {MAX_QUALITY}], got {quality}"
        )

    if quality < PASS_THRESHOLD:
        repetitions = 0
        interval = 1
    else:
        repetitions = state.repetitions + 1
        if repetitions == 1:
            interval = 1
        elif repetitions == 2:
            interval = 6
        else:
            interval = round(state.interval * state.easiness)

    easiness = _next_easiness(state.easiness, quality)

    due = now + interval * SECONDS_PER_DAY
    return replace(
        state,
        repetitions=repetitions,
        interval=interval,
        easiness=easiness,
        due=due,
    )


def select_next_word(
    words: list[Word],
    states: Mapping[str, ReviewState],
    now: float,
    rng: random.Random | None = None,
) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random

    def state_of(word: Word) -> ReviewState:
        return states.get(word.term, ReviewState())

    due_words = [w for w in words if state_of(w).is_due(now)]
    candidates = due_words if due_words else words

    earliest = min(state_of(w).due for w in candidates)
    most_overdue = [w for w in candidates if state_of(w).due == earliest]
    return chooser.choice(most_overdue)


class Scheduler:
    def __init__(
        self,
        words: Iterable[Word],
        states: Mapping[str, ReviewState] | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self.words: list[Word] = list(words)
        self._states: dict[str, ReviewState] = dict(states) if states else {}
        self.rng = rng if rng is not None else random.Random()

    def state_for(self, word: Word) -> ReviewState:
        return self._states.get(word.term, ReviewState())

    def next_word(self, now: float) -> Word:
        return select_next_word(self.words, self._states, now, self.rng)

    def record(self, word: Word, quality: int, now: float) -> ReviewState:
        new_state = update_state(self.state_for(word), quality, now)
        self._states[word.term] = new_state
        return new_state

    def export_states(self) -> dict[str, dict[str, float]]:
        return {term: state.as_dict() for term, state in self._states.items()}

    @classmethod
    def from_export(
        cls,
        words: Iterable[Word],
        data: Mapping[str, Mapping[str, float]],
        rng: random.Random | None = None,
    ) -> Scheduler:
        states = {term: ReviewState.from_dict(raw) for term, raw in data.items()}
        return cls(words, states=states, rng=rng)
