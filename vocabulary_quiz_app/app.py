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
        self.life = 3 # 답안 제출 기회 추가
        self.difficulty = 0 # 난이도 추가

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300")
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
        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)
        
        # 난이도 변경 버튼 추가
        buttons2 = ttk.Frame(root)
        buttons2.pack(pady=6)
        self.difficulty_button = ttk.Button(buttons2, text=f"난이도: {'상' if self.difficulty==1 else '하'}", command=self.change_difficulty)
        self.difficulty_button.pack(side=tk.LEFT, padx=6)
        
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    # 난이도 변경 메소드
    def change_difficulty(self) -> None:
        self.difficulty = 1 if self.difficulty == 0 else 0
        self.difficulty_button.config(text=f"난이도: {'상' if self.difficulty==1 else '하'}")

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.difficulty, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.next_button.state(["disabled"]) # 매 문제가 새로 주어지면, '다음' 버튼은 비활성화됨
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            # 기회가 다 소모되지 않았을 때의 로직 추가
            self.life -= 1
            if self.life > 0:
                self.feedback_var.set("오답입니다. 다시 한 번 시도해 보세요.")
                return
            # 기회가 다 소모되었을 땐 기존대로 처리
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.checked = True
        self.total += 1
        self.life = 3 # 정답을 맞추거나 기회를 다 소모하면 기회가 다시 주어짐
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        self.next_button.state(["!disabled"]) # 정답을 맞추거나 기회를 다 소모하면 '다음' 버튼이 활성화됨
