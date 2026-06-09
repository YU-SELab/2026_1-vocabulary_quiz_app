from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root =root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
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

        self.time_left = 10  # 제한 시간 10초
        self.timer_id: str | None = None  # 타이머 이벤트를 취소할 때 사용할 ID
        self.timer_var = tk.StringVar(value="남은 시간: 10초")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.timer_var, font=("NanumGothic", 12, "bold"), foreground="red").pack(pady=(10, 0))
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
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)

        self.time_left = 10
        self.timer_var.set("남은 시간: 10초")

        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

        self.checked = False
        self.update_timer()  # 타이머 카운트다운 시작

    def check_current(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        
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

    def update_timer(self) -> None:
        # 이미 문제를 풀었거나 게임이 멈춘 상태면 타이머를 돌리지 않음
        if self.checked:
            return

        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(f"남은 시간: {self.time_left}초")
            # 1초(1000밀리초) 후에 자기 자신(update_timer)을 다시 실행하도록 예약
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            # 0초가 되었을 때 처리 (시간 초과)
            self.checked = True
            self.total += 1
            self.feedback_var.set(f"시간 초과! 정답: {self.current.meaning if self.current else ''}")
            self.score_var.set(f"Score: {self.score}/{self.total}")
            self.check_button.state(["disabled"])