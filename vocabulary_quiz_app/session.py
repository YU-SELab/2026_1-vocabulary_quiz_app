from __future__ import annotations

import random
from dataclasses import dataclass, field

from vocabulary_quiz_app.quiz_logic import Word, draw_word


@dataclass
class QuizSession:
    """한 번의 퀴즈 진행 상태를 관리합니다.

    출제할 단어 묶음(words)과 함께 점수(score)·시도 횟수(total)·오답 목록(wrong)을
    들고 있습니다. record()로 채점 결과를 누적하고, accuracy()로 정답률을 구하며,
    review_session()으로 '지금까지 틀린 단어만 모은' 새 복습 세션을 만듭니다.
    """

    words: list[Word]
    rng: random.Random = field(default_factory=random.Random)
    score: int = 0
    total: int = 0
    wrong: list[Word] = field(default_factory=list)

    def draw(self) -> Word:
        """현재 단어 묶음에서 무작위로 한 단어를 뽑습니다."""
        return draw_word(self.words, self.rng)

    def record(self, word: Word, correct: bool) -> None:
        """채점 결과를 누적합니다.

        시도 횟수를 1 늘리고, 정답이면 점수를 올립니다. 틀린 경우에는
        같은 단어가 이미 들어 있지 않을 때만 오답 목록에 추가합니다
        (한 단어를 여러 번 틀려도 복습 목록에는 한 번만 들어가도록).
        """
        self.total += 1
        if correct:
            self.score += 1
        elif word not in self.wrong:
            self.wrong.append(word)

    def accuracy(self) -> float:
        """정답률(%)을 돌려줍니다. 아직 시도가 없으면 0.0을 반환합니다."""
        if self.total == 0:
            return 0.0
        return self.score / self.total * 100

    def has_wrong(self) -> bool:
        """복습할 오답이 하나라도 있으면 True."""
        return bool(self.wrong)

    def review_session(self, rng: random.Random | None = None) -> QuizSession:
        """지금까지 틀린 단어들만 모아 새 복습 세션을 만들어 돌려줍니다."""
        return QuizSession(words=list(self.wrong), rng=rng or random.Random())
