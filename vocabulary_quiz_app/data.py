from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

WORDS: list[Word] = [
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

WORD_TOPICS: dict[str, list[Word]] = {
    "전체 단어": WORDS,
    "기초 단어": [
        Word(term="apple", meaning="사과"),
        Word(term="book", meaning="책"),
        Word(term="door", meaning="문"),
        Word(term="water", meaning="물"),
    ],
    "생활 단어": [
        Word(term="chair", meaning="의자"),
        Word(term="friend", meaning="친구"),
        Word(term="music", meaning="음악"),
    ],
    "학교/자연 단어": [
        Word(term="flower", meaning="꽃"),
        Word(term="school", meaning="학교"),
        Word(term="summer", meaning="여름"),
    ],
}