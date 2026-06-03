from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, normalize_answer

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.direction = tk.StringVar(value="en_to_ko")

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.label_var = tk.StringVar(value="영단어")

        # 방향 선택 UI
        direction_frame = ttk.Frame(root)
        direction_frame.pack(pady=(12, 0))
        ttk.Radiobutton(direction_frame, text="영→한", variable=self.direction, value="en_to_ko", command=self.change_direction).pack(side=tk.LEFT, padx=8)
        ttk.Radiobutton(direction_frame, text="한→영", variable=self.direction, value="ko_to_en", command=self.change_direction).pack(side=tk.LEFT, padx=8)

        ttk.Label(root, textvariable=self.label_var).pack(pady=(8, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def change_direction(self) -> None:
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.label_var.set("영단어" if self.direction.get() == "en_to_ko" else "한국어")
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term if self.direction.get() == "en_to_ko" else self.current.meaning)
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
        
        # 방향에 따른 정답 판별
        if self.direction.get() == "en_to_ko":
            is_correct = check_answer(self.current, user_input)
            correct_answer = self.current.meaning
        else:
            is_correct = normalize_answer(user_input) == normalize_answer(self.current.term)
            correct_answer = self.current.term

        if is_correct:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {correct_answer}")
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])