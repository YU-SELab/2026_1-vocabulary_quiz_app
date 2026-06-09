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
        self.hint_showed = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        self.tip_var = tk.StringVar(value="Enter: 채점하기, shift Enter: 힌트보기")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        self.answer_entry.bind("<Return>", self.onEnterKeyPressed)
        self.answer_entry.bind("<Shift-Return>", self.get_hint)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)

        self.hint_button = ttk.Button(buttons, text="힌트", command=self.get_hint)
        self.hint_button.pack(side=tk.LEFT, padx=6)

        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        ttk.Label(root, textvariable=self.tip_var, font=("NanumGothic", 10)).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.tip_var.set("Enter: 채점하기, shift Enter: 힌트보기")
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.hint_showed = False
        self.check_button.state(["!disabled"])
        self.hint_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            a = 0.5 if self.hint_showed else 1
            self.score += a
            self.feedback_var.set(f"정답입니다! 점수 +{a}점!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        self.hint_button.state(["disabled"])

        self.tip_var.set("Enter: 다음 문제")

    def onEnterKeyPressed(self, event) -> None:
        if self.current is None:
            return
        
        if self.checked:
            self.next_word()
        else:
            self.check_current()

    def get_hint(self, event=None) -> None:
        if self.current is None or self.checked or self.hint_showed:
            return
        
        self.hint_showed = True
        
        self.feedback_var.set(f"힌트: {self.current.hint}")
        self.hint_button.state(["disabled"])

        self.tip_var.set("Enter: 채점하기")