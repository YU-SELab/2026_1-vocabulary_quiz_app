from __future__ import annotations

import random
import tkinter as tk
from tkinter import font, ttk

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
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

        root.configure(bg="#2d2d2d")  # 전체 배경을 짙은 회색으로 함
        style = ttk.Style()  # ttk 요소들의 스타일을 제어할 편집기 생성
        style.theme_use("default")  # 기본 테마 사용
        style.configure( # 텍스트 레이블의 배경은 짙은 회색, 글자는 흰색으로 함
            "TLabel", background="#2d2d2d", foreground="#ffffff"
        )
        style.configure( # 버튼들을 감싸는 프레임의 짙은 회색으로 함
            "TFrame", background="#2d2d2d"
        )
        style.configure( # 버튼의 배경을 회색, 글자를 흰색으로 하고, 테두리 제거함
            "TButton",
            background="#444444",
            foreground="#ffffff",
            borderwidth=0,
        )
        style.map( # 버튼에 마우스를 올렸을 때와 채점 완료 후 비활성화일 때의 색상 지정함
            "TButton",
            background=[("active", "#555555"), ("disabled", "#333333")],
            foreground=[("disabled", "#777777")],
        )

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = tk.Entry( #다크모드의 입력창을 색 지정을 위해 tk.Entry 사용
            root,
            font=("NanumGothic", 14),
            bg="#444444",  # 입력창의 배경을 회색으로 함
            fg="#ffffff",  # 글자를 흰색으로 함
            insertbackground="#ffffff",  #입력창 커서를 흰색으로 함
        )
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