from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, draw_word_from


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
        root.geometry("420x340")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="")
        self.review_btn_var = tk.StringVar(value="오답 복습 (0개)")

        ttk.Label(root, textvariable=self.mode_var).pack(pady=(8, 0))
        ttk.Label(root, text="영단어").pack(pady=(8, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.review_button = ttk.Button(buttons, textvariable=self.review_btn_var, command=self.start_review)
        self.review_button.pack(side=tk.LEFT, padx=6)
        self.review_button.state(["disabled"])

        self.back_button = ttk.Button(root, text="← 학습으로 돌아가기", command=self.stop_review)
        self.back_button.pack(pady=(0, 4))
        self.back_button.pack_forget()

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        pool = self.wrong_words if self.review_mode else self.words
        self.current = draw_word_from(pool, self.rng)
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
            if self.review_mode and self.current in self.wrong_words:
                self.wrong_words.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            if self.current not in self.wrong_words:
                self.wrong_words.append(self.current)
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        self._update_review_button()

    def start_review(self) -> None:
        if not self.wrong_words:
            return
        self.review_mode = True
        self.mode_var.set("🔁 오답 복습 모드")
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.back_button.pack(pady=(0, 4))
        self.next_word()

    def stop_review(self) -> None:
        self.review_mode = False
        self.mode_var.set("")
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.back_button.pack_forget()
        self.next_word()

    def _update_review_button(self) -> None:
        count = len(self.wrong_words)
        self.review_btn_var.set(f"오답 복습 ({count}개)")
        if count > 0:
            self.review_button.state(["!disabled"])
        else:
            self.review_button.state(["disabled"])