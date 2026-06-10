from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, WrongAnswerBook


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.wrong_book = WrongAnswerBook()
        self.review_mode = False
        self.review_words: list[Word] = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.entry = ttk.Entry(root, width=24, font=("NanumGothic", 14))
        self.entry.pack(pady=12)
        self.entry.bind("<Return>", lambda _: self._on_check())

        btn_frame = ttk.Frame(root)
        btn_frame.pack()
        self.check_btn = ttk.Button(btn_frame, text="확인", command=self._on_check)
        self.check_btn.grid(row=0, column=0, padx=4)
        self.next_btn = ttk.Button(btn_frame, text="다음", command=self._on_next, state="disabled")
        self.next_btn.grid(row=0, column=1, padx=4)
        self.review_btn = ttk.Button(btn_frame, text="오답 복습", command=self._on_review, state="disabled")
        self.review_btn.grid(row=0, column=2, padx=4)

        ttk.Label(root, textvariable=self.feedback_var, font=("NanumGothic", 12)).pack(pady=6)
        ttk.Label(root, textvariable=self.score_var).pack()

        self._load_next()

    def _load_next(self) -> None:
        pool = self.review_words if self.review_mode else self.words
        if not pool:
            if self.review_mode:
                self._on_review_done()
            else:
                self.word_var.set("단어가 없습니다.")
            return
        self.current = draw_word(pool, self.rng)
        self.word_var.set(self.current.term)
        self.feedback_var.set("")
        self.entry.delete(0, tk.END)
        self.entry.focus()
        self.checked = False
        self.check_btn.config(state="normal")
        self.next_btn.config(state="disabled")

    def _on_check(self) -> None:
        if self.checked or self.current is None:
            return
        user_input = self.entry.get()
        self.total += 1
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("✓ 정답!")
            if self.review_mode and self.current in self.review_words:
                self.review_words.remove(self.current)
        else:
            self.feedback_var.set(f"✗ 오답! 정답: {self.current.meaning}")
            if not self.review_mode:
                self.wrong_book.add(self.current)
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.checked = True
        self.check_btn.config(state="disabled")
        self.next_btn.config(state="normal")
        if not self.wrong_book.is_empty():
            self.review_btn.config(state="normal")

    def _on_next(self) -> None:
        self._load_next()

    def _on_review(self) -> None:
        self.review_words = self.wrong_book.get_words()
        self.wrong_book.clear()
        self.review_mode = True
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.feedback_var.set("오답 복습 시작!")
        self.review_btn.config(state="disabled")
        self._load_next()

    def _on_review_done(self) -> None:
        self.review_mode = False
        self.review_words = []
        self.word_var.set("복습 완료!")
        self.feedback_var.set("오답 복습이 끝났습니다.")
        self.check_btn.config(state="disabled")
        self.next_btn.config(state="disabled")
        self.review_btn.config(text="다시 시작", command=self._on_restart, state="normal")

    def _on_restart(self) -> None:
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.feedback_var.set("")
        self.review_btn.config(text="오답 복습", command=self._on_review, state="disabled")
        self._load_next()