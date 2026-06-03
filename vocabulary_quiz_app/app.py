from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    TIME_LIMIT_SECONDS = 10

    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.time_left = self.TIME_LIMIT_SECONDS
        self.timer_job: str | None = None

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.timer_var = tk.StringVar(value=f"제한시간: {self.TIME_LIMIT_SECONDS}초")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()
        ttk.Label(root, textvariable=self.timer_var).pack(pady=(6, 0))

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.stop_timer()
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        self.start_timer()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.stop_timer()
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def start_timer(self) -> None:
        self.time_left = self.TIME_LIMIT_SECONDS
        self.timer_var.set(f"제한시간: {self.time_left}초")
        self.timer_job = self.root.after(1000, self.tick_timer)

    def stop_timer(self) -> None:
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def tick_timer(self) -> None:
        if self.checked:
            self.timer_job = None
            return

        self.time_left -= 1
        self.timer_var.set(f"제한시간: {self.time_left}초")

        if self.time_left <= 0:
            self.timer_job = None
            self.mark_timeout()
            return

        self.timer_job = self.root.after(1000, self.tick_timer)

    def mark_timeout(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        self.feedback_var.set(f"시간 초과! 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
