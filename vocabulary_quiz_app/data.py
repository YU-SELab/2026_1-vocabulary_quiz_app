from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

STAGES: dict[str, list[Word]] = {
    "1단계": [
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
    ],
    "2단계": [
        Word(term="person", meaning="사람"),
        Word(term="life", meaning="삶"),
        Word(term="job", meaning="일"),
        Word(term="country", meaning="국가"),
        Word(term="earth", meaning="지구"),
        Word(term="problem", meaning="문제"),
        Word(term="way", meaning="길"),
        Word(term="language", meaning="언어"),
        Word(term="story", meaning="이야기"),
        Word(term="name", meaning="이름"),
        Word(term="hand", meaning="손"),
        Word(term="place", meaning="장소"),
        Word(term="practice", meaning="연습"),
        Word(term="work", meaning="일"),
        Word(term="important", meaning="중요한"),
    ],
}
