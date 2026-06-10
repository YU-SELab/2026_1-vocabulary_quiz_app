from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word,
    add_wrong_word,
    check_answer,
    draw_word,
    remove_wrong_word,
)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.wrong_words: list[Word] = []
        self.review_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(buttons, text="오답 복습", command=self.start_wrong_review).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def current_word_pool(self) -> list[Word]:
        return self.wrong_words if self.review_mode else self.words

    def next_word(self, keep_feedback: bool = False) -> None:
        if self.review_mode and not self.wrong_words:
            self.review_mode = False
            self.feedback_var.set("복습할 오답이 없어 일반 퀴즈로 돌아갑니다.")
            keep_feedback = True

        self.current = draw_word(self.current_word_pool(), self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        if not keep_feedback:
            self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        user_input = self.answer_entry.get()
        is_correct = check_answer(self.current, user_input)

        if not self.review_mode:
            self.total += 1

        if is_correct:
            if not self.review_mode:
                self.score += 1

            if self.review_mode:
                remove_wrong_word(self.wrong_words, self.current)
                if not self.wrong_words:
                    self.review_mode = False
                    self.feedback_var.set("정답입니다! 오답 복습을 완료했습니다.")
                else:
                    self.feedback_var.set("정답입니다!")
            else:
                self.feedback_var.set("정답입니다!")
        else:
            add_wrong_word(self.wrong_words, self.current)
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def start_wrong_review(self) -> None:
        if not self.wrong_words:
            self.feedback_var.set("복습할 오답이 없습니다.")
            return
        self.review_mode = True
        self.feedback_var.set("오답 복습을 시작합니다.")
        self.next_word(keep_feedback=True)
