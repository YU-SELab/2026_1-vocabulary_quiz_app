from __future__ import annotations

import math
import random
import time

from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str


@dataclass
class ReviewState:
    """망각 곡선 복습을 위한 단어별 상태."""

    wrong_count: int = 0
    correct_streak: int = 0
    interval_seconds: int = 0
    due_at: float = 0.0


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)


def format_seconds(seconds: int) -> str:
    """남은 복습 시간을 사람이 읽기 쉬운 한국어 문자열로 바꾼다."""
    safe_seconds = max(0, int(seconds))
    if safe_seconds < 60:
        return f"{safe_seconds}초"
    minutes, sec = divmod(safe_seconds, 60)
    if minutes < 60:
        return f"{minutes}분 {sec}초" if sec else f"{minutes}분"
    hours, minute = divmod(minutes, 60)
    return f"{hours}시간 {minute}분" if minute else f"{hours}시간"


class MistakeTracker:
    """오답 단어를 망각 곡선 방식으로 예약 복습하는 추적기.

    - 틀린 단어는 바로 계속 내지 않고 짧은 시간 뒤 복습 예약한다.
    - 복습에서 맞히면 다음 복습 간격이 길어진다.
    - 복습에서 계속 맞혀 MASTER_STREAK에 도달하면 복습 목록에서 제거한다.

    기존 코드/테스트와 호환되도록 add, reduce, pick, count_of, size, summary 메서드는
    유지했고, GUI에서는 due_size/pick_due/mark_correct/mark_wrong을 사용한다.
    """

    MASTER_STREAK = 3
    WRONG_INTERVALS_SECONDS = (30, 60, 180, 300, 600)
    CORRECT_INTERVALS_SECONDS = (60, 180, 600, 1800, 3600)

    def __init__(self) -> None:
        self._states: dict[Word, ReviewState] = {}

    @property
    def counts(self) -> dict[Word, int]:
        # 예전 MistakeTracker가 공개하던 {단어: 오답 횟수} 형태를 유지한다.
        return {word: state.wrong_count for word, state in self._states.items()}

    def _get_now(self, now: float | None = None) -> float:
        return time.time() if now is None else now

    def _wrong_interval(self, wrong_count: int) -> int:
        index = min(max(wrong_count, 1) - 1, len(self.WRONG_INTERVALS_SECONDS) - 1)
        return self.WRONG_INTERVALS_SECONDS[index]

    def _correct_interval(self, correct_streak: int) -> int:
        index = min(
            max(correct_streak, 1) - 1,
            len(self.CORRECT_INTERVALS_SECONDS) - 1,
        )
        return self.CORRECT_INTERVALS_SECONDS[index]

    def _weight_of(self, word: Word) -> int:
        state = self._states[word]
        # 많이 틀린 단어일수록, 아직 연속 정답이 적을수록 조금 더 자주 뽑히게 한다.
        return max(1, state.wrong_count + (self.MASTER_STREAK - state.correct_streak))

    def add(self, word: Word, now: float | None = None) -> int:
        # 기존 이름 유지: 틀린 단어 등록 = 망각 곡선 복습 예약
        return self.mark_wrong(word, now)

    def mark_wrong(self, word: Word, now: float | None = None) -> int:
        current_time = self._get_now(now)
        state = self._states.get(word, ReviewState())
        state.wrong_count += 1
        state.correct_streak = 0
        state.interval_seconds = self._wrong_interval(state.wrong_count)
        state.due_at = current_time + state.interval_seconds
        self._states[word] = state
        return state.interval_seconds

    def reduce(self, word: Word) -> None:
        # 기존 테스트 호환용: 오답 횟수를 직접 줄이는 단순 감소 로직.
        # 실제 앱의 망각 곡선 복습 성공 처리는 mark_correct를 사용한다.
        if word in self._states:
            self._states[word].wrong_count -= 1
            if self._states[word].wrong_count <= 0:
                del self._states[word]

    def mark_correct(self, word: Word, now: float | None = None) -> int | None:
        """복습 단어를 맞혔을 때 다음 복습 간격을 예약한다.

        반환값:
        - None: 추적 중이 아닌 단어
        - 0: 충분히 연속 정답을 맞혀 복습 완료
        - 양수 초: 다음 복습까지 남은 예약 간격
        """
        if word not in self._states:
            return None

        current_time = self._get_now(now)
        state = self._states[word]
        state.correct_streak += 1
        state.wrong_count = max(0, state.wrong_count - 1)

        if state.correct_streak >= self.MASTER_STREAK:
            del self._states[word]
            return 0

        state.interval_seconds = self._correct_interval(state.correct_streak)
        state.due_at = current_time + state.interval_seconds
        return state.interval_seconds

    def due_words(self, now: float | None = None) -> list[Word]:
        current_time = self._get_now(now)
        return [word for word, state in self._states.items() if state.due_at <= current_time]

    def due_size(self, now: float | None = None) -> int:
        return len(self.due_words(now))

    def pending_size(self, now: float | None = None) -> int:
        return self.size() - self.due_size(now)

    def next_due_in_seconds(self, now: float | None = None) -> int | None:
        if not self._states:
            return None
        current_time = self._get_now(now)
        next_due_at = min(state.due_at for state in self._states.values())
        return max(0, math.ceil(next_due_at - current_time))

    def pick(self, rng: random.Random | None = None) -> Word:
        # 기존 동작 유지: 예약 시간이 아직 안 됐어도 전체 오답 목록에서 가중치 추출한다.
        if not self._states:
            raise ValueError("Mistake list is empty")
        chooser = rng if rng is not None else random
        words = list(self._states.keys())
        weights = [self._weight_of(word) for word in words]
        return chooser.choices(words, weights=weights, k=1)[0]

    def pick_due(self, rng: random.Random | None = None, now: float | None = None) -> Word:
        due_words = self.due_words(now)
        if not due_words:
            raise ValueError("No due mistake words")
        chooser = rng if rng is not None else random
        weights = [self._weight_of(word) for word in due_words]
        return chooser.choices(due_words, weights=weights, k=1)[0]

    def count_of(self, word: Word) -> int:
        state = self._states.get(word)
        return 0 if state is None else state.wrong_count

    def correct_streak_of(self, word: Word) -> int:
        state = self._states.get(word)
        return 0 if state is None else state.correct_streak

    def size(self) -> int:
        return len(self._states)

    def summary(self, now: float | None = None) -> str:
        if not self._states:
            return "없음"

        current_time = self._get_now(now)
        items: list[str] = []
        sorted_items = sorted(
            self._states.items(),
            key=lambda item: (item[1].due_at, item[0].term),
        )
        for word, state in sorted_items:
            wait_seconds = max(0, math.ceil(state.due_at - current_time))
            if wait_seconds == 0:
                due_text = "지금 복습"
            else:
                due_text = f"{format_seconds(wait_seconds)} 후"
            items.append(
                f"{word.term}×{state.wrong_count} "
                f"/ 숙련 {state.correct_streak}/{self.MASTER_STREAK} "
                f"/ {due_text}"
            )
        return ", ".join(items)


# 제한시간이 있는 한 문제의 점수를 계산한다.
# - 맞히면 기본 점수(base) + 남은 시간 1초당 보너스(bonus_per_second)
# - 틀리거나 시간 초과면 0점
def score_with_time_bonus(
    is_correct: bool,
    seconds_left: int,
    base: int = 10,
    bonus_per_second: int = 2,
) -> int:
    if not is_correct:
        return 0
    # 음수 시간이 들어와도 0으로 막아 점수가 깎이지 않게 한다
    safe_seconds = max(0, seconds_left)
    return base + safe_seconds * bonus_per_second
