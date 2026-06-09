from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, Wrong, check_answer, draw_word, wrong_answer


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.original_words = words.copy()
        self.rng = random.Random()
        self.current: Word | None = None
        self.wrong_word = []
        self.checked = False
        self.score = 0
        self.total = 0
        self.wrong_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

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
        self.check_button.pack(side=tk.LEFT, padx=6)
        self.wrong_button = ttk.Button(buttons, text="오답 off", command=self.wrong_mode_toggle)
        self.wrong_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def wrong_mode_toggle(self) -> None:
        self.wrong_mode = not self.wrong_mode
        if self.wrong_mode:
            self.wrong_button.config(text="오답 on")
            self.words = [wrong for wrong in self.wrong_word]
            if len(self.wrong_word) == 0:
                self.word_var.set("오답이 없습니다")
        else:
            self.wrong_button.config(text="오답 off")
            self.words = self.original_words
        self.next_word()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            if self.wrong_mode:
                if self.current in self.wrong_word:
                    self.wrong_word.remove(self.current)
                if self.current in self.words:
                    self.words.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            if not any(wrong.term == wrong_answer(self.current, user_input).term for wrong in self.wrong_word):
                self.wrong_word.append(wrong_answer(self.current, user_input))
            print(self.wrong_word)
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
