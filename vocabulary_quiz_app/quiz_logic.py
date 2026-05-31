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
    """단어 목록에서 하나의 단어를 무작위로 선택합니다.

    Args:
        words: 선택할 단어 목록입니다.
        rng: 테스트 재현성을 위해 사용할 난수 생성기입니다.
            지정하지 않으면 기본 random 모듈을 사용합니다.

    Returns:
        선택된 Word 객체입니다.

    Raises:
        ValueError: 단어 목록이 비어 있는 경우 발생합니다.
    """
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)
