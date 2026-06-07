from __future__ import annotations

import random

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str
    
#오늘 푼 단어 목록
@dataclass
class SessionRecord:
   

    #(Word, 정답여부)튜플을 순서대로 쌓는 리스트 
    attempts:list[tuple[Word, bool]] = field(default_factory=list)

    def record(self, word:Word, correct:bool) -> None:
        """채점할 때마다 호출해서 결과를 기록"""
        self.attempts.append((word,correct))

    @property
    def total(self) -> int:
        #총 시도 횟수
        return len(self.attempts)

    @property
    def correct_count(self) -> int:
        #정답 횟수
        return sum(1 for _, ok in self.attempts if ok)

    def words_seen(self) -> list[tuple[Word, bool]]:
       #(Word, 정답여부) 리스트를 순서대로 반환
        return list(self.attempts)

def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)
