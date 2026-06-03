from __future__ import annotations #기본 단어 목록

from vocabulary_quiz_app.quiz_logic import Word

WORDS: list[Word] = [
    #초급단어
    Word(term="apple", meaning="사과", difficulty="초급"),
    Word(term="book", meaning="책", difficulty="초급"),
    Word(term="chair", meaning="의자", difficulty="초급"),
    Word(term="door", meaning="문", difficulty="초급"),
    Word(term="flower", meaning="꽃", difficulty="초급"),
    Word(term="friend", meaning="친구", difficulty="초급"),
    Word(term="music", meaning="음악", difficulty="초급"),
    Word(term="school", meaning="학교", difficulty="초급"),
    Word(term="summer", meaning="여름", difficulty="초급"),
    Word(term="water", meaning="물", difficulty="초급"),

    #중급단어
    Word(term="ahieve", meaning="성취하다", difficulty="중급"),
    Word(term="believe", meaning="믿다", difficulty="중급"),
    Word(term="consider", meaning="고려하다", difficulty="중급"),

    #고급단어
    Word(term="consequence", meaning="결과", difficulty="고급"),
    Word(term="ubiqutious", meaning="어디에나 있는", difficulty="고급"),
    Word(term="meticulous", meaning="꼼꼼한", difficulty="고급"),
]
