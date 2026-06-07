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


        self.incorrect_words: list[Word] = []
        self.review_pool: list[Word] = []
        self.is_review_mode = False  #

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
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


        self.review_button = ttk.Button(
            buttons, text="오답 복습", command=self.start_review, state=["disabled"]
        )
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        if self.is_review_mode:
            if not self.review_pool:
                self.is_review_mode = False
                self.feedback_var.set("🎉 오답 복습 완료, 일반 모드로 돌아갑니다.")
                self.score_var.set(f"Score: {self.score}/{self.total}")
                if self.incorrect_words:
                    self.review_button.state(["!disabled"])
                else:
                    self.review_button.state(["disabled"])
                self.current = draw_word(self.words, self.rng)
            else:
                self.current = draw_word(self.review_pool, self.rng)
        else:
            self.current = draw_word(self.words, self.rng)

        if self.is_review_mode and self.current:
            self.word_var.set(f"[복습] {self.current.term}")
        else:
            self.word_var.set(self.current.term if self.current else "")

        self.answer_entry.delete(0, tk.END)
        if not self.is_review_mode or self.review_pool:
            self.feedback_var.set(
                "복습 진행" if self.is_review_mode else ""
            )
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        user_input = self.answer_entry.get().strip()

        if check_answer(self.current, user_input):
            if not self.is_review_mode:
                self.score += 1
            self.feedback_var.set("정답")
            if self.is_review_mode and self.current in self.review_pool:
                self.review_pool.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning} ❌")
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)

        if not self.is_review_mode:
            self.total += 1
            self.score_var.set(f"Score: {self.score}/{self.total}")
            if self.incorrect_words:
                self.review_button.state(["!disabled"])
        else:
            self.score_var.set(f"복습 남은 단어: {len(self.review_pool)}개")

        self.check_button.state(["disabled"])

    def start_review(self) -> None:
        if not self.incorrect_words:
            return

        self.is_review_mode = True
        self.review_pool = list(self.incorrect_words)
        self.incorrect_words = []

        self.review_button.state(["disabled"])  
        self.feedback_var.set("📖 오답 복습 시작")
        self.next_word()
