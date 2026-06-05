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
class ReviewTracker:
    """틀린 단어를 모으고 복습/통계를 관리하는 보조 클래스."""

    def __init__(self):
        self.wrong_words = []   # [(word, correct_answer), ...]
        self.total = 0          # 푼 문제 수
        self.correct = 0        # 맞힌 문제 수

    def record(self, word, correct_answer, is_correct):
        """채점 결과를 한 건 기록한다."""
        self.total += 1
        if is_correct:
            self.correct += 1
        else:
            # 같은 단어 중복 저장 방지
            if (word, correct_answer) not in self.wrong_words:
                self.wrong_words.append((word, correct_answer))

    def remove_if_correct(self, word):
        """복습 모드에서 다시 맞히면 오답 목록에서 제거."""
        self.wrong_words = [w for w in self.wrong_words if w[0] != word]

    def accuracy(self):
        """정답률(%)을 반환. 푼 문제가 없으면 0."""
        if self.total == 0:
            return 0.0
        return round(self.correct / self.total * 100, 1)

    def has_review(self):
        return len(self.wrong_words) > 0