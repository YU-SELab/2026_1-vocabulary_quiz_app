from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, stages: dict[str, list[Word]]) -> None:
        self.stages = stages
        self.stage_names = list(stages.keys())
        self.words: list[Word] = []
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("460x340")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.stage_var = tk.StringVar(value=self.stage_names[0])

        stage_frame = ttk.Frame(root)
        stage_frame.pack(pady=(12, 4))
        ttk.Label(stage_frame, text="단계:").pack(side=tk.LEFT, padx=(0, 6))
        stage_selector = ttk.Combobox(
            stage_frame,
            textvariable=self.stage_var,
            values=self.stage_names,
            state="readonly",
            width=10,
            font=("NanumGothic", 11),
        )
        stage_selector.pack(side=tk.LEFT)
        stage_selector.bind("<<ComboboxSelected>>", self.change_stage)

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

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.load_stage(self.stage_var.get())

    def load_stage(self, stage_name: str) -> None:
        self.words = self.stages[stage_name]
        self.score = 0
        self.total = 0
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.next_word()

    def change_stage(self, event: tk.Event | None = None) -> None:
        self.load_stage(self.stage_var.get())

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
