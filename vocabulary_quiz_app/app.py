from __future__ import annotations

import random
import tkinter as tk

from functools import partial
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, make_choices


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.choice_mode = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x360")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        # 입력 모드와 객관식 모드를 같은 자리에서 전환하기 위해 한 영역 안에 둡니다.
        quiz_area = ttk.Frame(root)
        quiz_area.pack(pady=10)

        # 직접 입력 모드: 뜻을 타이핑해서 채점합니다.
        self.input_frame = ttk.Frame(quiz_area)
        self.answer_entry = ttk.Entry(self.input_frame, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=(0, 8), ipadx=6, ipady=4)
        self.check_button = ttk.Button(self.input_frame, text="채점", command=self.check_current)
        self.check_button.pack()

        # 객관식 모드: 뜻 보기 버튼 4개 중 하나를 눌러 채점합니다.
        self.choice_frame = ttk.Frame(quiz_area)
        self.choice_buttons: list[ttk.Button] = []
        for _ in range(4):
            button = ttk.Button(self.choice_frame, width=24)
            button.configure(command=partial(self.choose, button))
            button.pack(pady=3)
            self.choice_buttons.append(button)

        self.input_frame.pack()

        controls = ttk.Frame(root)
        controls.pack(pady=4)
        ttk.Button(controls, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        ttk.Button(controls, text="모드 전환", command=self.toggle_mode).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def toggle_mode(self) -> None:
        self.choice_mode = not self.choice_mode
        if self.choice_mode:
            self.input_frame.pack_forget()
            self.choice_frame.pack()
        else:
            self.choice_frame.pack_forget()
            self.input_frame.pack()
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        if self.choice_mode:
            choices = make_choices(self.current, self.words, 4, self.rng)
            for button, meaning in zip(self.choice_buttons, choices):
                button.configure(text=meaning)
                button.state(["!disabled"])
        else:
            self.answer_entry.focus()
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        if check_answer(self.current, self.answer_entry.get()):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def choose(self, button: ttk.Button) -> None:
        # 누른 보기의 뜻을 입력칸에 채워서 기존 채점 로직을 그대로 사용합니다.
        if self.current is None or self.checked:
            return
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.insert(0, button.cget("text"))
        self.check_current()
        for choice_button in self.choice_buttons:
            choice_button.state(["disabled"])
