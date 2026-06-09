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

def get_user_tier_by_score(score, total_questions=10):
    """신규 기능: 맞춘 개수와 점수에 따라 유저에게 고유한 학습 등급(티어)을 부여하는 로직"""
    if total_questions <= 0:
        return "측정 불가"

    accuracy = (score / total_questions) * 100

    if accuracy >= 90:
      return "영단어 신전의 마스터"
    elif accuracy >= 70:
      return "거침없는 번역가"
    elif accuracy >= 40:
      return "무럭무럭 자라는 새싹"
    else:
      return "알을 깨고 나오는 중"

