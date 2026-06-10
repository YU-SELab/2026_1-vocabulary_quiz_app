from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
from vocabulary_quiz_app.data import WORDS_BY_LEVEL


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300")
        root.resizable(False, False)

        self.container = tk.Frame(root)
        self.container.pack(fill=tk.BOTH, expand=True)

        self._show_start_screen()

    # ── 시작 화면 ──────────────────────────────────────────────
    def _show_start_screen(self) -> None:
        for w in self.container.winfo_children():
            w.destroy()

        frame = ttk.Frame(self.container, padding=30)
        frame.pack(expand=True)

        ttk.Label(frame, text="Vocabulary Quiz", font=("NanumGothic", 22, "bold")).pack(pady=(0, 24))

        ttk.Label(frame, text="난이도 선택").pack(anchor=tk.W)

        self.level_var = tk.StringVar(value="하")
        for level in ("하", "중", "상"):
            ttk.Radiobutton(frame, text=level, variable=self.level_var, value=level).pack(anchor=tk.W, padx=16)

        ttk.Button(frame, text="시작", command=self._start_quiz).pack(pady=(20, 0), ipadx=16, ipady=4)

    # ── 퀴즈 화면 ──────────────────────────────────────────────
    def _start_quiz(self) -> None:
        level = self.level_var.get()
        self.words = WORDS_BY_LEVEL[level]
        self.score = 0
        self.total = 0

        for w in self.container.winfo_children():
            w.destroy()

        frame = ttk.Frame(self.container, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        self.word_var = tk.StringVar(value="")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        level_label = ttk.Label(frame, text=f"난이도: {level}", font=("NanumGothic", 10))
        level_label.pack(anchor=tk.E)

        ttk.Label(frame, text="영단어").pack(pady=(8, 4))
        ttk.Label(frame, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(frame, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", self._on_enter)

        buttons = ttk.Frame(frame)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="처음으로", command=self._show_start_screen).pack(side=tk.LEFT, padx=6)

        ttk.Label(frame, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(frame, textvariable=self.score_var).pack()

        self.next_word()

    def _on_enter(self, _event: object = None) -> None:
        if self.checked:
            self.next_word()
        else:
            self.check_current()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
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
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
