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
        self.score = 0
        self.total = 0

        self.is_eng_to_kor = True

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.mode_label_var = tk.StringVar(value="영단어")
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, textvariable=self.mode_label_var).pack(pady=(16, 4))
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

        self.toggle_button = ttk.Button(root, text="모드 변경 (현재: 영->한)", command=self.toggle_mode)
        self.toggle_button.pack(pady=10)

        self.next_word()

    def toggle_mode(self) -> None:
        self.is_eng_to_kor = not self.is_eng_to_kor
        
        if self.is_eng_to_kor:
            self.toggle_button.config(text="모드 변경 (현재: 영->한)")
            self.mode_label_var.set("영단어")
        else:
            self.toggle_button.config(text="모드 변경 (현재: 한->영)")
            self.mode_label_var.set("뜻")
            
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        
        if self.is_eng_to_kor:
            self.word_var.set(self.current.term)
        else:
            self.word_var.set(self.current.meaning)
            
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
        
        if self.is_eng_to_kor:
            is_correct = check_answer(self.current, user_input)
            correct_answer = self.current.meaning
        else:
            is_correct = (user_input.strip().lower() == self.current.term.strip().lower())
            correct_answer = self.current.term

        if is_correct:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {correct_answer}")
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])