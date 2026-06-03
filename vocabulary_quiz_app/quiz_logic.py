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
# ✨ [신규 기능] 오답 노트를 기반으로 재도전 퀴즈를 수행하는 함수 추가
def run_wrong_answer_quiz(wrong_words: list[Word]) -> None:
    """
    틀린 단어 리스트를 받아 재도전 퀴즈를 진행하는 함수
    """
    if not wrong_words:
        print("\n🎉 틀린 단어가 없습니다! 완벽합니다!")
        return

    print("\n" + "=" * 40)
    print(f"❌ 오답 노트: 총 {len(wrong_words)}개의 틀린 단어가 있습니다.")
    for idx, word in enumerate(wrong_words, 1):
        print(f"  {idx}. {word.term} : {word.meaning}")
    print("=" * 40)

    retry = input("틀린 문제를 다시 풀어보시겠습니까? (y/n): ").strip().lower()
    if retry != 'y':
        print("오답 노트를 종료합니다.")
        return

    print("\n🔄 오답 노트 재도전 시작!")
    retry_score = 0
    
    # 틀린 단어들을 재도전할 때는 순서를 섞어서 출제
    shuffled_words = list(wrong_words)
    random.shuffle(shuffled_words)

    for word in shuffled_words:
        user_input = input(f"❓ '{word.term}'의 뜻은 무엇인가요?: ")
        if check_answer(word, user_input):
            print("정답입니다! 👍")
            retry_score += 2
        else:
            print(f"아쉽습니다. 정답은 '{word.meaning}'입니다. 😢")

    print(f"\n🏁 재도전 결과: {len(wrong_words)}문제 중 {retry_score // 2}문제를 맞췄습니다!")

