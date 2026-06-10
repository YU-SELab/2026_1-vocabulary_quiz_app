from datetime import date, timedelta

from vocabulary_quiz_app.daily_challenge import (
    calculate_streak,
    get_daily_words,
    today_key,
)
from vocabulary_quiz_app.quiz_logic import Word

WORDS = [Word(term=str(i), meaning=str(i)) for i in range(20)]


def test_get_daily_words_count() -> None:
    result = get_daily_words(WORDS)
    assert len(result) == 5


def test_get_daily_words_same_day_same_result() -> None:
    assert get_daily_words(WORDS) == get_daily_words(WORDS)


def test_get_daily_words_all_unique() -> None:
    result = get_daily_words(WORDS)
    assert len(result) == len(set(w.term for w in result))


def test_get_daily_words_fewer_than_limit() -> None:
    small = WORDS[:3]
    assert len(get_daily_words(small)) == 3


def test_calculate_streak_empty_record() -> None:
    assert calculate_streak({}) == 0


def test_calculate_streak_today_completed() -> None:
    today = date.today().isoformat()
    record = {today: {"completed": True, "score": 5, "total": 5}}
    assert calculate_streak(record) == 1


def test_calculate_streak_consecutive_days() -> None:
    today = date.today()
    record = {
        (today - timedelta(days=i)).isoformat(): {"completed": True, "score": 5, "total": 5}
        for i in range(3)
    }
    assert calculate_streak(record) == 3


def test_calculate_streak_broken_chain() -> None:
    today = date.today()
    record = {
        today.isoformat(): {"completed": True, "score": 5, "total": 5},
        (today - timedelta(days=2)).isoformat(): {"completed": True, "score": 5, "total": 5},
    }
    assert calculate_streak(record) == 1


def test_calculate_streak_today_not_done() -> None:
    today = date.today()
    yesterday = (today - timedelta(days=1)).isoformat()
    record = {yesterday: {"completed": True, "score": 5, "total": 5}}
    assert calculate_streak(record) == 1
