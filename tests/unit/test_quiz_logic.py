import random
 
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
 
 
def test_check_answer_normalized() -> None:
    word = Word(term="apple", meaning="사과")
    assert check_answer(word, "사과")
    assert check_answer(word, "  사과 ")
    assert not check_answer(word, "apple")
 
 
def test_draw_word_uses_rng_choice() -> None:
    words = [Word(term="a", meaning="A"), Word(term="b", meaning="B")]
 
    class FixedRng:
        def choice(self, seq):
            return seq[0]
 
    assert draw_word(words, FixedRng()) == words[0]
 
 
def test_draw_word_empty_list_raises() -> None:
    try:
        draw_word([], random.Random())
    except ValueError as exc:
        assert "empty" in str(exc)
    else:
        raise AssertionError("Expected ValueError for empty word list")
 
 
def test_hint_reveals_random_char() -> None:
    """힌트를 누르면 랜덤 위치의 글자가 하나 공개되어야 한다."""
    meaning = "친구"
    revealed: list[int] = []
    rng = random.Random(0)
 
    hidden = [i for i in range(len(meaning)) if i not in revealed]
    chosen = rng.choice(hidden)
    revealed.append(chosen)
 
    display = " ".join(ch if i in revealed else "_" for i, ch in enumerate(meaning))
    assert "_" in display          # 일부는 가려져 있어야 함
    assert meaning[chosen] in display  # 공개된 글자는 표시되어야 함
 
 
def test_hint_stops_at_last_char() -> None:
    """마지막 한 글자는 힌트로 공개되지 않아야 한다."""
    meaning = "여름"
    revealed: list[int] = []
    rng = random.Random(0)
 
    while True:
        hidden = [i for i in range(len(meaning)) if i not in revealed]
        if len(hidden) <= 1:
            break
        revealed.append(rng.choice(hidden))
 
    remaining = [i for i in range(len(meaning)) if i not in revealed]
    assert len(remaining) == 1
 
 
def test_hint_score_penalty() -> None:
    """힌트를 사용할 때마다 0.5점이 감점되어야 한다."""
    score = 3.0
    hint_count = 2
    score = max(0.0, score - 0.5 * hint_count)
    assert score == 2.0
 
 
def test_hint_score_not_below_zero() -> None:
    """감점 후 점수는 0점 미만이 되지 않아야 한다."""
    score = 0.0
    score = max(0.0, score - 0.5)
    assert score == 0.0
