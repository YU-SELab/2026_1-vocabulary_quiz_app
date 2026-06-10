from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, WrongWordTracker, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.review_mode = False
        self.tracker = WrongWordTracker()
        self._saved_score = 0
        self._saved_total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="")

        ttk.Label(root, textvariable=self.mode_var, foreground="blue").pack(pady=(8, 0))
        ttk.Label(root, text="영단어").pack(pady=(4, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.review_button = ttk.Button(buttons, text="오답 복습", command=self.start_review)
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        pool = self.tracker.get_wrong_words() if self.review_mode else self.words
        if not pool:
            if self.review_mode:
                messagebox.showinfo("복습 완료", "오답 단어를 모두 맞혔습니다!")
                self._exit_review()
                return
            return
        self.current = draw_word(pool, self.rng)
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
            if self.review_mode:
                self.tracker.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            if not self.review_mode:
                self.tracker.record(self.current)
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def start_review(self) -> None:
        if not self.tracker.has_wrong_words():
            messagebox.showinfo("오답 복습", "복습할 오답 단어가 없습니다.")
            return
        self.review_mode = True
        self._saved_score = self.score
        self._saved_total = self.total
        wrong_count = len(self.tracker.get_wrong_words())
        self.mode_var.set(f"[오답 복습 모드] 복습 단어: {wrong_count}개")
        self.review_button.state(["disabled"])
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.next_word()

    def _exit_review(self) -> None:
        self.review_mode = False
        self.mode_var.set("")
        self.review_button.state(["!disabled"])
        self.score = self._saved_score
        self.total = self._saved_total
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.next_word()