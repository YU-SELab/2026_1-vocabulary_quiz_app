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

        self.wrong_words: list[Word] = []
        self.review_mode = False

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
        ttk.Button(
            buttons,
            text="오답 복습",
            command=self.review_wrong_answers,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        if self.review_mode and self.wrong_words:
            self.current = self.rng.choice(self.wrong_words)
        else:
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

            if self.review_mode and self.current in self.wrong_words:
                self.wrong_words.remove(self.current)

                if not self.wrong_words:
                    self.review_mode = False
                    self.feedback_var.set("오답 복습 완료!")
                else:
                    self.feedback_var.set(
                        "정답입니다! 오답 목록에서 제거되었습니다."
                    )
            else:
                self.feedback_var.set("정답입니다!")

        else:
            if self.current not in self.wrong_words:
                self.wrong_words.append(self.current)

            self.feedback_var.set(
                f"오답입니다. 정답: {self.current.meaning}"
            )

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
    
    def review_wrong_answers(self) -> None:
        if not self.wrong_words:
            self.feedback_var.set("복습할 오답이 없습니다.")
            return

        self.review_mode = True
        self.feedback_var.set("오답 복습 모드")
        self.next_word()