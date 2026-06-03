from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

#예문 추가
WORDS: list[Word] = [
    Word(term="apple", meaning="사과",examples=("I like apple juice.",)),
    Word(term="book", meaning="책",examples=("This book is a Nobel Prize-winning book.",)),
    Word(term="chair", meaning="의자",examples=("This chair is very comfortable.",)),
    Word(term="door", meaning="문",examples=("The subway door is closing.",)),
    Word(term="flower", meaning="꽃",examples=("I gave flowers to my lover.",)),
    Word(term="friend", meaning="친구",examples=("I went to the amusement park with my friend.",)),
    Word(term="music", meaning="음악",examples=("I listen to music every night.",)),
    Word(term="school", meaning="학교",examples=("I ate lunch with my teacher at school.",)),
    Word(term="summer", meaning="여름",examples=("It was such a hot summer.",)),
    Word(term="water", meaning="물",examples=("I drank a glass of cold water.",)),
]

