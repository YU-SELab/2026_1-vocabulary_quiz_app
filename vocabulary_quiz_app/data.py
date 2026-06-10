from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

WORDS_EASY: list[Word] = [
    Word(term="apple", meaning="사과"),
    Word(term="book", meaning="책"),
    Word(term="chair", meaning="의자"),
    Word(term="door", meaning="문"),
    Word(term="flower", meaning="꽃"),
    Word(term="friend", meaning="친구"),
    Word(term="music", meaning="음악"),
    Word(term="school", meaning="학교"),
    Word(term="summer", meaning="여름"),
    Word(term="water", meaning="물"),
]

WORDS_MEDIUM: list[Word] = [
    Word(term="border", meaning="국경"),
    Word(term="courage", meaning="용기"),
    Word(term="culture", meaning="문화"),
    Word(term="damage", meaning="손해"),
    Word(term="debate", meaning="토론"),
    Word(term="economy", meaning="경제"),
    Word(term="harvest", meaning="수확"),
    Word(term="journey", meaning="여행"),
    Word(term="knowledge", meaning="지식"),
    Word(term="liberty", meaning="자유"),
]

WORDS_HARD: list[Word] = [
    Word(term="adversity", meaning="역경"),
    Word(term="catastrophe", meaning="재앙"),
    Word(term="controversy", meaning="논란"),
    Word(term="hypothesis", meaning="가설"),
    Word(term="integrity", meaning="진실성"),
    Word(term="jurisdiction", meaning="관할권"),
    Word(term="paradox", meaning="역설"),
    Word(term="phenomenon", meaning="현상"),
    Word(term="sovereignty", meaning="주권"),
    Word(term="tribunal", meaning="법정"),
]

WORDS_BY_LEVEL: dict[str, list[Word]] = {
    "하": WORDS_EASY,
    "중": WORDS_MEDIUM,
    "상": WORDS_HARD,
}

WORDS = WORDS_EASY
