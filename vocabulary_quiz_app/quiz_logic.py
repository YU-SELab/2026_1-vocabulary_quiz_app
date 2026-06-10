from __future__ import annotations

import random

from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)


class MistakeTracker:
    """단어별 '오답 횟수'를 세는 추적기.
    많이 틀린 단어일수록 복습에서 더 자주 뽑히도록 가중치 추출을 한다."""

    def __init__(self) -> None:
        # {단어: 남은 오답 횟수}. 횟수가 곧 '뽑힐 가중치'가 된다.
        self.counts: dict[Word, int] = {}

    def add(self, word: Word) -> None:
        # 틀리면 오답 횟수 +1 (처음이면 0에서 시작해 1이 됨)
        self.counts[word] = self.counts.get(word, 0) + 1

    def reduce(self, word: Word) -> None:
        # 복습에서 맞히면 오답 횟수 -1, 0 이하가 되면 목록에서 아예 제거
        if word in self.counts:
            self.counts[word] -= 1
            if self.counts[word] <= 0:
                del self.counts[word]

    def pick(self, rng: random.Random | None = None) -> Word:
        # 오답 횟수를 가중치로 삼아 한 단어를 뽑는다.
        # 예: apple이 3, book이 1이면 apple이 약 3배 자주 나온다.
        if not self.counts:
            raise ValueError("Mistake list is empty")
        chooser = rng if rng is not None else random
        words = list(self.counts.keys())
        weights = list(self.counts.values())
        # choices는 가중치 추출이며 리스트를 돌려주므로 [0]으로 한 개만 꺼낸다
        return chooser.choices(words, weights=weights, k=1)[0]

    def count_of(self, word: Word) -> int:
        # 특정 단어의 남은 오답 횟수 (피드백 문구용)
        return self.counts.get(word, 0)

    def size(self) -> int:
        return len(self.counts)

    def summary(self) -> str:
        # "apple×3, book×1" 처럼 현재 복습 목록을 한 줄로 보여준다
        if not self.counts:
            return "없음"
        return ", ".join(f"{w.term}×{c}" for w, c in self.counts.items())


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
