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

# [신규 기능추가] OX 진위형 퀴즈를 위한 전용 함수들

def generate_ox_question(current_word: Word, all_words: list[Word], rng: random.Random | None = None) -> tuple[str, bool]:
    """
    현재 단어를 기반으로 OX 퀴즈용 뜻과 정답 여부를 생성합니다.
    50% 확률로 진짜 뜻(True)을 반환하고, 50% 확률로 다른 단어의 가짜 뜻(False)을 반환합니다.
    """
    if not all_words:
        raise ValueError("Word list is empty")
        
    chooser = rng if rng is not None else random
    
    # 50% 확률로 True(진짜 뜻), False(가짜 뜻) 결정
    is_true_meaning = chooser.choice([True, False])
    
    # 만약 단어장에 단어가 1개밖에 없다면 무조건 진짜 뜻만 보여줘야 함
    if is_true_meaning or len(all_words) <= 1:
        return current_word.meaning, True
    else:
        # 현재 단어를 제외한 나머지 단어들 중에서 무작위로 가짜 뜻 추출
        wrong_candidates = [w for w in all_words if w.term != current_word.term]
        wrong_word = chooser.choice(wrong_candidates)
        return wrong_word.meaning, False


def check_ox_answer(user_choice: bool, correct_relation: bool) -> bool:
    """
    유저가 누른 버튼(O=True, X=False)과 실제 관계(맞음=True, 틀림=False)가 일치하는지 채점합니다.
    """
    return user_choice == correct_relation
