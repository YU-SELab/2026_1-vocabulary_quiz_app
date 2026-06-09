from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

WORDS: list[Word] = [
    Word(term="apple", meaning="사과", example="I eat an apple every day."), # 예문 추가
    Word(term="book", meaning="책", example="She is reading a book."),
    Word(term="chair", meaning="의자", example="Please sit on the chair."),
    Word(term="door", meaning="문", example="He opened the door."),
    Word(term="flower", meaning="꽃", example="The flower smells sweet."),
    Word(term="friend", meaning="친구", example="He is my best friend."),
    Word(term="music", meaning="음악", example="I love listening to music"),
    Word(term="school", meaning="학교", example="We go to school."),
    Word(term="summer", meaning="여름", example="Summer is hot."),
    Word(term="water", meaning="물", example="Drink more water."),
]
