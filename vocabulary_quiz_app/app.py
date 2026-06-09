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

        # self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        # self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        #메인 창에 힌트 버튼 공간 생성
        HintBox = ttk.Frame(root)
        #힌트 버튼 공간 화면에 배치
        HintBox.pack(pady=12)
        self.answer_entry = ttk.Entry(HintBox, font=("NanumGothic", 14))
        self.answer_entry.pack(side=tk.LEFT, ipadx=6, ipady=4)
        #힌트 버튼 공간에 힌트 버튼 생성 및 배치       
        ttk.Button(HintBox, text="힌트", command=self.show_hint).pack(side=tk.LEFT, padx=6)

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

    #힌트 메서드 추가
    def show_hint(self) -> None:
        #단어가 없거나 채점 후면 힌트 버튼 눌러도 반응 없음
        if self.current is None or self.checked:
         return 0
        #정답의 첫글자만 보여주고 나머지는 @로 가림
        hint = self.current.meaning[0] + "@" * (len(self.current.meaning) - 1)
        #힌트 텍스트 설정
        self.feedback_var.set(f"이 문제의 힌트는: {hint}")