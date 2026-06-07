from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    LEVELS,
    Word,
    available_categories,
    check_answer,
    draw_word,
    filter_words,
)

ALL_OPTION = "전체"


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.filtered_words: list[Word] = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        filter_frame = ttk.Frame(root)
        filter_frame.pack(pady=(16, 0))

        ttk.Label(filter_frame, text="카테고리").grid(row=0, column=0, padx=(0, 4))
        self.category_var = tk.StringVar(value=ALL_OPTION)
        self.category_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.category_var,
            values=[ALL_OPTION, *available_categories(words)],
            state="readonly",
            width=8,
        )
        self.category_combo.grid(row=0, column=1, padx=(0, 12))
        self.category_combo.bind("<<ComboboxSelected>>", self.on_filter_changed)

        ttk.Label(filter_frame, text="난이도").grid(row=0, column=2, padx=(0, 4))
        self.level_var = tk.StringVar(value=ALL_OPTION)
        self.level_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.level_var,
            values=[ALL_OPTION, *LEVELS],
            state="readonly",
            width=8,
        )
        self.level_combo.grid(row=0, column=3)
        self.level_combo.bind("<<ComboboxSelected>>", self.on_filter_changed)

        ttk.Label(root, text="영단어").pack(pady=(12, 4))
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

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.apply_filter()

    def on_filter_changed(self, _event: object = None) -> None:
        self.apply_filter()

    def apply_filter(self) -> None:
        category = self.category_var.get()
        level = self.level_var.get()
        self.filtered_words = filter_words(
            self.words,
            category=None if category == ALL_OPTION else category,
            level=None if level == ALL_OPTION else level,
        )
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")

        if not self.filtered_words:
            self.current = None
            self.checked = True
            self.word_var.set("해당 조건의 단어가 없습니다")
            self.feedback_var.set("")
            self.answer_entry.delete(0, tk.END)
            self.check_button.state(["disabled"])
            return

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.filtered_words, self.rng)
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
