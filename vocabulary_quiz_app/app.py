from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root #root저장
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # 타이머 변수
        self.remaining_time = 10
        self.timer_id = None

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x330")
        root.resizable(False, False)

        #타이머 표시 라벨
        self.timer_label = ttk.Label(root, text=f"남은 시간: {self.remaining_time}초", font=("NanumGthic", 12))
        self.timer_label.pack(pady=5)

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

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def update_timer(self) -> None:
        if self.remaining_time > 0:
            self.remaining_time -= 1
            self.timer_label.config(text=f"남은 시간: {self.remaining_time}초")
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.feedback_var.set("시간 초과!")
            self.check_current()

    def next_word(self) -> None:
        #타이머 초기화
        if self.timer_id:
            self.root.after_cancel(self.timer_id)

        self.remaining_time = 10
        self.timer_label.config(text=f"남은 시간: {self.remaining_time}초")
        self.update_timer()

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
        
        #정답 확인 시 타이머 정지
        if self.timer_id:
            self.root.after_cancel(self.timer_id)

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
