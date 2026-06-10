from __future__ import annotations

from vocabulary_quiz_app.quiz_logic import Word

EASY_WORDS: list[Word] = [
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

HARD_WORDS: list[Word] = [
    Word(term="ambiguous", meaning="애매한"),
    Word(term="consequence", meaning="결과"),
    Word(term="efficient", meaning="효율적인"),
    Word(term="hypothesis", meaning="가설"),
    Word(term="interpret", meaning="해석하다"),
    Word(term="maintain", meaning="유지하다"),
    Word(term="phenomenon", meaning="현상"),
    Word(term="significant", meaning="중요한"),
    Word(term="sufficient", meaning="충분한"),
    Word(term="temporary", meaning="일시적인"),
]

WORDS: list[Word] = EASY_WORDS