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
        self.challenge_score = 0          # 챌린지 점수 추가
        self.challenge_mode = False       # 챌린지 모드 여부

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

        # 버튼 묶음
        self.normal_buttons = ttk.Frame(root)
        self.normal_buttons.pack(pady=6)
        ttk.Button(self.normal_buttons, text="챌린지", command=self.start_challenge).pack(side=tk.LEFT, padx=6)  # 추가
        self.check_button = ttk.Button(self.normal_buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(self.normal_buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        # 챌린지 버튼 추가
        self.challenge_buttons = ttk.Frame(root)
        self.challenge_check_button = ttk.Button(self.challenge_buttons, text="채점", command=self.check_challenge)
        self.challenge_check_button.pack(side=tk.LEFT, padx=6)

        # 결과 버튼 추가
        self.result_buttons = ttk.Frame(root)
        ttk.Button(self.result_buttons, text="다시하기", command=self.start_challenge).pack(side=tk.LEFT, padx=6)
        ttk.Button(self.result_buttons, text="홈", command=self.go_home).pack(side=tk.LEFT, padx=6)

        self.feedback_label = ttk.Label(root, textvariable=self.feedback_var)
        self.feedback_label.pack(pady=8)
        self.score_label = ttk.Label(root, textvariable=self.score_var)
        self.score_label.pack()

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
        if not self.challenge_mode:
            self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

   
    # 챌린지 모드
   

    def start_challenge(self) -> None:
        self.challenge_score = 0
        self.challenge_mode = True
        self.score_label.pack_forget()
        self.normal_buttons.pack_forget()
        self.result_buttons.pack_forget()
        self.challenge_buttons.pack(pady=6)
        self.feedback_var.set("점수: 0")
        self.challenge_check_button.state(["!disabled"])
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.focus()

    def check_challenge(self) -> None:
        if self.current is None:
            return
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.challenge_score += 1
            self.feedback_var.set(f"점수: {self.challenge_score}")
            self.current = draw_word(self.words, self.rng)
            self.word_var.set(self.current.term)
            self.answer_entry.delete(0, tk.END)
            self.answer_entry.focus()
        else:
            self.feedback_var.set(f"최종 점수: {self.challenge_score}점")
            self.challenge_buttons.pack_forget()
            self.result_buttons.pack(pady=6)

    def go_home(self) -> None:
        self.challenge_mode = False
        self.score_label.pack()
        self.result_buttons.pack_forget()
        self.normal_buttons.pack(pady=6)
        self.next_word()