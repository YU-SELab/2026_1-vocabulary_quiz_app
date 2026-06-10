from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.original_words = list(words)
        self.words = list(words)
        self.incorrect_words: list[Word] = []
        self.review_mode = False
        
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

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="[일반 모드] 문제를 풀어보세요!")

        ttk.Label(root, textvariable=self.mode_var, foreground="blue").pack(pady=(8, 0))
        ttk.Label(root, text="영단어").pack(pady=(8, 4))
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

        self.next_word()

    def next_word(self) -> None:
        if not self.words:
            if self.incorrect_words:
                response = messagebox.askyesno(
                    "퀴즈 종료", 
                    f"문제를 다 풀었습니다!\n틀린 문제({len(self.incorrect_words)}개)를 복습하시겠습니까?"
                )
                if response:
                    self.words = list(self.incorrect_words)
                    self.incorrect_words = []
                    self.review_mode = True
                    self.mode_var.set("🔥 [오답 복습 모드] 틀린 문제를 다시 풀어보세요!")
                else:
                    self.reset_quiz()
                    return
            else:
                messagebox.showinfo("축하합니다!", "모든 문제를 맞췄습니다! 처음부터 다시 시작합니다.")
                self.reset_quiz()
                return

        if not self.words:
            return

        self.current = draw_word(self.words, self.rng)
        
        if self.current in self.words:
            self.words.remove(self.current)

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
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)
                
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def reset_quiz(self) -> None:
        self.words = list(self.original_words)
        self.incorrect_words = []
        self.review_mode = False
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.mode_var.set("[일반 모드] 문제를 풀어보세요!")
        self.next_word()