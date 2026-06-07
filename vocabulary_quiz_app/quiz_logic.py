from __future__ import annotations
from dataclasses import dataclass, field
import random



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


@dataclass
class QuizSession:
    """퀴즈 세션 상태를 관리하며 오답 단어를 추적합니다."""

    words: list[Word]
    wrong_words: list[Word] = field(default_factory=list)

    def record_wrong(self, word: Word) -> None:
        """오답 단어를 목록에 추가합니다"""
        self.wrong_words.append(word)

    def has_wrong_words(self) -> bool:
        return len(self.wrong_words) > 0

    def get_unique_wrong_words(self) -> list[Word]:
        """오답 단어 목록을 반환합니다."""
        seen: set[Word] = set()
        result: list[Word] = []
        for w in self.wrong_words:
            if w not in seen:
                seen.add(w)
                result.append(w)
        return result