from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, word_categories: dict[str, list[Word]]) -> None:
        # 전체 단어장을 카테고리별로 보관
        # 처음에는 첫 번째 카테고리로 퀴즈를 시작.
        self.word_categories = word_categories
        self.category_names = list(word_categories)
        self.words = word_categories[self.category_names[0]]
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x330")
        root.resizable(False, False)

        self.category_var = tk.StringVar(value=self.category_names[0])
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # 여러 카테고리 중 하나를 고르는 영역.
        category_frame = ttk.Frame(root)
        category_frame.pack(pady=(16, 4))
        ttk.Label(category_frame, text="카테고리").pack(side=tk.LEFT, padx=(0, 8))
        self.category_combo = ttk.Combobox(
            category_frame,
            textvariable=self.category_var,
            values=self.category_names,
            state="readonly",
            width=12,
        )
        self.category_combo.pack(side=tk.LEFT)
        self.category_combo.bind("<<ComboboxSelected>>", self.change_category)

        ttk.Label(root, text="영단어").pack(pady=(10, 4))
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

    def change_category(self, event: tk.Event[tk.Misc] | None = None) -> None:
        # 카테고리를 바꾸면 해당 단어장으로 교체 후 점수를 초기화.
        selected_category = self.category_var.get()
        self.words = self.word_categories[selected_category]
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.next_word()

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
