# vocabulary_quiz_app/data.py
from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

WORDS: list[Word] = [
    Word(term="apple", meaning="사과", example="I ate a sweet apple."),
    Word(term="book", meaning="책", example="She is reading an interesting book."),
    Word(term="chair", meaning="의자", example="Please sit on this chair."),
    Word(term="door", meaning="문", example="Don't forget to close the door."),
    Word(term="flower", meaning="꽃", example="The flower smells wonderful."),
    Word(term="friend", meaning="친구", example="He is my best friend."),
    Word(term="music", meaning="음악", example="Listening to music makes me happy."),
    Word(term="school", meaning="학교", example="We go to school every weekday."),
    Word(term="summer", meaning="여름", example="I love swimming in summer."),
    Word(term="water", meaning="물", example="Drink plenty of water every day."),
]