from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, QuizSession


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.review_mode = False
        self.session = QuizSession(words=self.words)

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="")

        ttk.Label(root, textvariable=self.mode_var).pack(pady=(10, 0))
        ttk.Label(root, text="영단어").pack(pady=(6, 4))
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
            buttons, text="오답 복습", command=self.start_review
        )
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self._update_review_button()
        self.next_word()

    def next_word(self) -> None:
        word_pool = self.session.get_unique_wrong_words() if self.review_mode else self.words
        if not word_pool:
            if self.review_mode:
                self.review_mode = False
                self.mode_var.set("")
                self.feedback_var.set("✅ 오답 복습 완료!")
                self.word_var.set("")
                self.answer_entry.delete(0, tk.END)
            return
        self.current = draw_word(word_pool, self.rng)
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
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            if self.review_mode and self.current in self.session.wrong_words:
                self.session.wrong_words.remove(self.current)
        else:
            self.session.record_wrong(self.current)
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        self._update_review_button()

    def start_review(self) -> None:
        if not self.session.has_wrong_words():
            return
        self.review_mode = True
        self.mode_var.set("📝 오답 복습 모드")
        self.next_word()

    def _update_review_button(self) -> None:
        if self.session.has_wrong_words():
            self.review_button.state(["!disabled"])
        else:
            self.review_button.state(["disabled"])