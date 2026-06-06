from __future__ import annotations

import random
import tkinter as tk
from tkinter import font, ttk

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:

    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  # 창 속성 제어를 위해 root를 인스턴스 변수로 저장
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        # 체크박스가 들어갈 공간을 확보하기 위해 세로 크기를 280에서 320으로 살짝 늘렸습니다.
        root.geometry("420x320")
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
        self.check_button = ttk.Button(
            buttons, text="채점", command=self.check_current
        )
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        # ------------------------------------------------------
        # [새 기능 UI] 창 항상 위 고정 체크박스 추가
        # ------------------------------------------------------
        self.topmost_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            root,
            text="📌 창 항상 위에 고정",
            variable=self.topmost_var,
            command=self.toggle_topmost,
        ).pack(pady=12)
        # ------------------------------------------------------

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

    # ------------------------------------------------------
    # [새 기능 로직] 체크박스 상태에 따라 상단 고정을 켜고 끄는 메서드
    # ------------------------------------------------------
    def toggle_topmost(self) -> None:
        self.root.attributes("-topmost", self.topmost_var.get())