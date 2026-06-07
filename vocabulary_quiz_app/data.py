from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

WORDS: list[Word] = [
    Word(term="apple", meaning="사과", category="음식", level="초급"),
    Word(term="bread", meaning="빵", category="음식", level="초급"),
    Word(term="book", meaning="책", category="사물", level="초급"),
    Word(term="chair", meaning="의자", category="사물", level="초급"),
    Word(term="door", meaning="문", category="사물", level="초급"),
    Word(term="flower", meaning="꽃", category="자연", level="초급"),
    Word(term="friend", meaning="친구", category="사람", level="초급"),
    Word(term="school", meaning="학교", category="장소", level="초급"),
    Word(term="summer", meaning="여름", category="자연", level="초급"),
    Word(term="water", meaning="물", category="자연", level="초급"),
    Word(term="bridge", meaning="다리", category="사물", level="중급"),
    Word(term="doctor", meaning="의사", category="사람", level="중급"),
    Word(term="harvest", meaning="수확", category="자연", level="중급"),
    Word(term="music", meaning="음악", category="예술", level="중급"),
    Word(term="village", meaning="마을", category="장소", level="중급"),
    Word(term="ambition", meaning="야망", category="추상", level="고급"),
    Word(term="architecture", meaning="건축", category="예술", level="고급"),
    Word(term="gratitude", meaning="감사", category="추상", level="고급"),
    Word(term="philosophy", meaning="철학", category="학문", level="고급"),
]
