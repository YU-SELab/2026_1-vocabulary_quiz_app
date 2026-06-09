from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer
from vocabulary_quiz_app.session import QuizSession


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.rng = random.Random()
        # 점수·오답 목록·정답률 등 진행 상태는 QuizSession이 관리합니다.
        self.session = QuizSession(words=list(words), rng=self.rng)
        self.current: Word | None = None
        self.checked = False
        self.review_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.mode_var = tk.StringVar(value="전체 모드")
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0 (0%)")

        ttk.Label(root, textvariable=self.mode_var).pack(pady=(10, 0))
        ttk.Label(root, text="영단어").pack(pady=(6, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.review_button = ttk.Button(
            buttons, text="오답 복습", command=self.start_review
        )
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self._update_review_button()
        self.next_word()

    def _update_score_label(self) -> None:
        session = self.session
        self.score_var.set(
            f"Score: {session.score}/{session.total} ({session.accuracy():.0f}%)"
        )

    def _update_review_button(self) -> None:
        # 복습할 오답이 있을 때만 '오답 복습' 버튼을 활성화합니다.
        if self.session.has_wrong():
            self.review_button.state(["!disabled"])
        else:
            self.review_button.state(["disabled"])

    def next_word(self) -> None:
        # 복습 모드에서 단어가 하나도 없으면(예: 빈 복습) 안내만 표시합니다.
        if not self.session.words:
            self.current = None
            self.word_var.set("(단어 없음)")
            self.feedback_var.set("출제할 단어가 없습니다.")
            self.check_button.state(["disabled"])
            return
        self.current = self.session.draw()
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        user_input = self.answer_entry.get()
        correct = check_answer(self.current, user_input)
        self.session.record(self.current, correct)
        if correct:
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self._update_score_label()
        self._update_review_button()
        self.check_button.state(["disabled"])

    def start_review(self) -> None:
        # 지금까지 틀린 단어들만 모아 복습 세션을 새로 시작합니다.
        if not self.session.has_wrong():
            self.feedback_var.set("복습할 오답이 없습니다.")
            return
        self.session = self.session.review_session(rng=self.rng)
        self.review_mode = True
        self.mode_var.set(f"복습 모드 (오답 {len(self.session.words)}개)")
        self._update_score_label()
        self._update_review_button()
        self.next_word()
