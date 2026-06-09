from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # Smart Pass
        self.pass_words = []
        self.review_mode = False
        self.hard_words = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("520x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(
            root,
            textvariable=self.word_var,
            font=("NanumGothic", 24)
        ).pack()

        self.answer_entry = ttk.Entry(
            root,
            font=("NanumGothic", 14)
        )
        self.answer_entry.pack(
            pady=12,
            ipadx=6,
            ipady=4
        )

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)

        self.check_button = ttk.Button(
            buttons,
            text="채점",
            command=self.check_current
        )
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="Pass",
            command=self.pass_word
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="다음",
            command=self.next_word
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="복습",
            command=self.start_review
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(
            root,
            textvariable=self.feedback_var
        ).pack(pady=8)

        ttk.Label(
            root,
            textvariable=self.score_var
        ).pack()

        self.next_word()

    def pass_word(self) -> None:
        if self.current is None:
            return

        self.pass_words.append(self.current)

        self.feedback_var.set(
            "Pass! 나중에 다시 출제됩니다."
        )

        self.next_word()

    def start_review(self) -> None:
        if len(self.pass_words) == 0:
            self.feedback_var.set(
                "복습할 단어가 없습니다."
            )
            return

        self.review_mode = True

        self.feedback_var.set(
            "📚 Smart Pass 복습 시작!"
        )

        self.next_word()

    def next_word(self) -> None:

        if self.review_mode and len(self.pass_words) > 0:

            self.current = self.pass_words.pop(0)

        else:

            self.current = draw_word(
                self.words,
                self.rng
            )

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
        self.total += 1

        user_input = self.answer_entry.get()

        correct = check_answer(
            self.current,
            user_input
        )

        if correct:

            self.score += 1

            if self.review_mode:

                self.feedback_var.set(
                    "⭐ 복습 성공!"
                )

            else:

                self.feedback_var.set(
                    "정답입니다!"
                )

        else:

            if self.review_mode:

                if self.current.term not in self.hard_words:

                    self.hard_words.append(
                        self.current.term
                    )

                self.feedback_var.set(
                    f"⚠️ 어려운 단어 등록: {self.current.term}"
                )

            else:

                self.feedback_var.set(
                    f"오답입니다. 정답: {self.current.meaning}"
                )

        self.score_var.set(
            f"Score: {self.score}/{self.total}"
        )

        self.check_button.state(["disabled"])