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


def get_initial_consonants(text: str) -> str:
    """[신규 기능] 한국어 단어의 초성을 추출하여 반환하는 함수"""
    # 한글 유니코드 시작(가: 0xAC00) 및 초성 리스트
    CHOSUNG = [
        "ㄱ", "ㄲ", "ㄴ", "ㄷ", "ㄸ", "ㄹ", "ㅁ", "ㅂ", "ㅃ", 
        "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅉ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"
    ]
    result = []
    for char in text:
        if "가" <= char <= "힣"[:1]:  # 한글 범위 체크
            char_code = ord(char) - 0xAC00
            chosung_index = char_code // (21 * 28)
            result.append(CHOSUNG[chosung_index])
        else:
            # 공백이나 숫자가 섞여 있다면 그대로 유지
            result.append(char)
    return "".join(result)