from __future__ import annotations

import random

from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def prompt_text(word: Word, reverse: bool = False) -> str:
    """문제로 화면에 보여줄 텍스트를 고른다.

    reverse=False면 영어 단어(term)를, reverse=True면 한국어 뜻(meaning)을
    문제로 출제한다.
    """
    return word.meaning if reverse else word.term


def expected_answer(word: Word, reverse: bool = False) -> str:
    """정답으로 인정할 텍스트를 고른다.

    출제 방향(reverse)에 따라 prompt_text와 반대쪽 값이 정답이 된다.
    reverse=False면 한국어 뜻이, reverse=True면 영어 단어가 정답이다.
    """
    return word.term if reverse else word.meaning


def check_answer(word: Word, user_input: str, reverse: bool = False) -> bool:
    # reverse 값에 따라 비교 대상(정답)이 영어 단어 / 한국어 뜻으로 바뀐다.
    # 양쪽 모두 normalize_answer로 다듬어 공백·대소문자 차이를 무시하고 비교한다.
    return normalize_answer(user_input) == normalize_answer(expected_answer(word, reverse))


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)