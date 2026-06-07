from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

WORDS: list[Word] = [
    #easy 난이도 단어
    Word(term="apple", meaning="사과", difficulty="Easy"),
    Word(term="book", meaning="책", difficulty="Easy"),
    Word(term="chair", meaning="의자", difficulty="Easy"),
    Word(term="door", meaning="문", difficulty="Easy"),
    Word(term="flower", meaning="꽃", difficulty="Easy"),
    Word(term="friend", meaning="친구", difficulty="Easy"),
    Word(term="music", meaning="음악", difficulty="Easy"),
    Word(term="school", meaning="학교", difficulty="Easy"),
    Word(term="summer", meaning="여름", difficulty="Easy"),
    Word(term="water", meaning="물", difficulty="Easy"),

    #hard 난이도 단어
    Word(term="ubiquitous", meaning="어디에나 있는", difficulty="Hard"),
    Word(term="ephemeral", meaning="수명이 짧은", difficulty="Hard"),
    Word(term="obfuscate", meaning="애매하게 하다", difficulty="Hard"),
    Word(term="asynchronous", meaning="동시에 일어나지 않는", difficulty="Hard"),
    Word(term="deprecated", meaning="더 이상 사용되지 않는", difficulty="Hard"),
    Word(term="scrupulous", meaning="양심적인", difficulty="Hard"),
    Word(term="conundrum", meaning="수수께끼", difficulty="Hard"),
]
