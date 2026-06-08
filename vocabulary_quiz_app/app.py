from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    generate_choices,
)

SHORT_ANSWER_MODE = "주관식"
MULTIPLE_CHOICE_MODE = "객관식"
CHOICE_COUNT = 4


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.current_choices: list[str] = []
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value=SHORT_ANSWER_MODE)

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        mode_frame = ttk.Frame(root)
        mode_frame.pack(pady=(8, 0))
        ttk.Label(mode_frame, text="모드").pack(side=tk.LEFT, padx=(0, 6))
        ttk.Radiobutton(
            mode_frame,
            text="주관식 (입력)",
            value=SHORT_ANSWER_MODE,
            variable=self.mode_var,
            command=self.on_mode_changed,
        ).pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(
            mode_frame,
            text="객관식 (선택)",
            value=MULTIPLE_CHOICE_MODE,
            variable=self.mode_var,
            command=self.on_mode_changed,
        ).pack(side=tk.LEFT, padx=4)

        self.answer_area = ttk.Frame(root)
        self.answer_area.pack(pady=12)

        self.answer_entry = ttk.Entry(self.answer_area, font=("NanumGothic", 14))
        self.answer_entry.grid(row=0, column=0, ipadx=6, ipady=4)

        self.choice_frame = ttk.Frame(self.answer_area)
        self.choice_frame.grid(row=0, column=0)
        self.choice_buttons: list[ttk.Button] = []
        for index in range(CHOICE_COUNT):
            button = ttk.Button(
                self.choice_frame,
                text="",
                width=14,
                command=lambda index=index: self.select_choice(index),
            )
            button.grid(row=index // 2, column=index % 2, padx=4, pady=4)
            self.choice_buttons.append(button)
        self.choice_frame.grid_remove()

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.grid(row=0, column=0, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).grid(
            row=0, column=1, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def on_mode_changed(self) -> None:
        if self.mode_var.get() == MULTIPLE_CHOICE_MODE:
            self.answer_entry.grid_remove()
            self.choice_frame.grid()
            self.check_button.grid_remove()
        else:
            self.choice_frame.grid_remove()
            self.answer_entry.grid()
            self.check_button.grid()
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.feedback_var.set("")
        self.checked = False

        if self.mode_var.get() == MULTIPLE_CHOICE_MODE:
            self._start_multiple_choice_round()
        else:
            self._start_short_answer_round()

    def _start_short_answer_round(self) -> None:
        self.answer_entry.delete(0, tk.END)
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def _start_multiple_choice_round(self) -> None:
        assert self.current is not None
        self.current_choices = generate_choices(
            self.current, self.words, CHOICE_COUNT, self.rng
        )
        for button, meaning in zip(self.choice_buttons, self.current_choices):
            button.configure(text=meaning)
            button.state(["!disabled"])
        for button in self.choice_buttons[len(self.current_choices) :]:
            button.configure(text="")
            button.state(["disabled"])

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

    def select_choice(self, index: int) -> None:
        if self.current is None or self.checked or index >= len(self.current_choices):
            return
        self.checked = True
        self.total += 1
        selected = self.current_choices[index]
        if selected == self.current.meaning:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        for button in self.choice_buttons:
            button.state(["disabled"])
