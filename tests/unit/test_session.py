import random

from vocabulary_quiz_app.quiz_logic import Word
from vocabulary_quiz_app.session import QuizSession

WORDS = [
    Word(term="apple", meaning="사과"),
    Word(term="book", meaning="책"),
    Word(term="chair", meaning="의자"),
]


def test_record_updates_score_and_total() -> None:
    session = QuizSession(words=list(WORDS))
    session.record(WORDS[0], correct=True)
    session.record(WORDS[1], correct=False)
    assert session.score == 1
    assert session.total == 2


def test_wrong_words_collected_without_duplicates() -> None:
    session = QuizSession(words=list(WORDS))
    session.record(WORDS[1], correct=False)
    session.record(WORDS[1], correct=False)  # 같은 단어 또 틀려도 중복 추가 안 됨
    session.record(WORDS[2], correct=False)
    assert session.wrong == [WORDS[1], WORDS[2]]
    assert session.has_wrong() is True


def test_accuracy_percentage() -> None:
    session = QuizSession(words=list(WORDS))
    assert session.accuracy() == 0.0  # 시도가 없으면 0
    session.record(WORDS[0], correct=True)
    session.record(WORDS[1], correct=False)
    session.record(WORDS[2], correct=True)
    assert session.accuracy() == 2 / 3 * 100


def test_review_session_contains_only_wrong_words() -> None:
    session = QuizSession(words=list(WORDS))
    session.record(WORDS[0], correct=True)
    session.record(WORDS[1], correct=False)
    session.record(WORDS[2], correct=False)

    review = session.review_session()

    assert review.words == [WORDS[1], WORDS[2]]
    assert review.score == 0
    assert review.total == 0
    assert review.has_wrong() is False  # 새 세션은 아직 오답이 없음


def test_review_session_is_independent_of_original() -> None:
    session = QuizSession(words=list(WORDS))
    session.record(WORDS[0], correct=False)
    review = session.review_session()
    # 복습 세션에서 채점해도 원본 세션 점수는 그대로여야 합니다.
    review.record(WORDS[0], correct=True)
    assert session.score == 0
    assert session.total == 1


def test_draw_returns_word_from_pool() -> None:
    session = QuizSession(words=list(WORDS), rng=random.Random(0))
    assert session.draw() in WORDS


def test_empty_session_has_no_wrong() -> None:
    session = QuizSession(words=[])
    assert session.has_wrong() is False
    assert session.accuracy() == 0.0
