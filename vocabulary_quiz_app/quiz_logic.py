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

import os

def get_user_tier_by_score(score, total_questions=10):
    """[기존 기능] 맞춘 개수와 점수에 따라 유저에게 고유한 학습 등급(티어)을 부여"""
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

def save_and_display_learning_dashboard(username, score, total_questions, failed_words):
    """
    [신규 고급 기능] 학습 기록 저장, 정답률 통계 산출, 오답 복습 파일 생성을 
    하나의 대시보드로 통합 관리하는 고급 로직
    """
    if total_questions <= 0:
        return
        
    accuracy = (score / total_questions) * 100
    tier = get_user_tier_by_score(score, total_questions)
   
    try:
        with open("local_history.txt", "a", encoding="utf-8") as f:
            f.write(f"유저: {username} | 점수: {score}/{total_questions} | 정답률: {accuracy:.1f}% | 티어: {tier}\n")
    except Exception:
        pass

   
    if failed_words:
        try:
            with open("review_notebook.txt", "a", encoding="utf-8") as f:
                for word in failed_words:
                    f.write(f"{word}\n")
        except Exception:
            pass

    
    print("\n" + "="*50)
    print(f"{username}님의 실시간 학습 분석 대시보드")
    print("="*50)
    print(f"최종 정답률 : {accuracy:.1f}%")
    print(f"획득한 티어 : {tier}")
    
    if accuracy >= 80:
        print("분석 피드백: 아주 훌륭한 어휘력을 가지고 있습니다! 상위 난이도에 도전해 보세요.")
    elif accuracy >= 50:
        print("분석 피드백: 안정적인 점수대입니다. 틀린 단어 위주로 복습해 보세요.")
    else:
        print("분석 피드백: 기초 체력이 필요합니다. 생성된 오답노트 파일(review_notebook.txt)을 확인하세요!")
    print("="*50 + "\n")




