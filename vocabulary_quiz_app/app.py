from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word,
    WrongAnswerReview,
    check_answer,
    draw_word,
)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.review = WrongAnswerReview()
        self.review_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x330")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="일반 학습 | 복습할 단어: 0개")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()
        ttk.Label(root, textvariable=self.mode_var).pack(pady=(4, 0))

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )
        self.review_button = ttk.Button(
            buttons, text="오답 복습", command=self.start_review
        )
        self.review_button.pack(side=tk.LEFT, padx=6)
        self.review_button.state(["disabled"])

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        if self.review_mode and len(self.review) == 0:
            self.review_mode = False

        source = self.review.words if self.review_mode else self.words
        self.current = draw_word(source, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.update_review_status()
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            if self.review_mode:
                self.review.mark_mastered(self.current)
                if len(self.review) == 0:
                    self.review_mode = False
                    self.feedback_var.set("정답입니다! 오답 복습을 완료했습니다.")
                else:
                    self.feedback_var.set("정답입니다! 복습 목록에서 제외했습니다.")
            else:
                self.feedback_var.set("정답입니다!")
        else:
            self.review.add(self.current)
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        self.update_review_status()

    def start_review(self) -> None:
        if len(self.review) == 0:
            return
        self.review_mode = True
        self.next_word()

    def update_review_status(self) -> None:
        mode = "오답 복습" if self.review_mode else "일반 학습"
        self.mode_var.set(f"{mode} | 복습할 단어: {len(self.review)}개")
        if self.review_mode or len(self.review) == 0:
            self.review_button.state(["disabled"])
        else:
            self.review_button.state(["!disabled"])
