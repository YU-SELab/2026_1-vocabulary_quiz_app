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
        # 단어 리스트가 비어있을 때 예외 처리
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)


# ✨ [신규 기능 추가] 단어의 첫 글자와 글자 수를 알려주는 힌트 생성 함수
def get_word_hint(word: Word) -> str:
    meaning = word.meaning.strip()
    if not meaning:
        return "힌트가 없습니다."
    
    first_char = meaning[0]  # 첫 글자 추출
    length = len(meaning)    # 전체 글자 수
    
    return f"💡 힌트: 이 단어는 '{first_char}'로 시작하는 {length}글자 단어입니다!"