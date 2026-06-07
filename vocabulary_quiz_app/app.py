from __future__ import annotations

import random
import time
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

        #단어 시간 기억 변수
        self.start_time = 0.0
        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        #  제한 시간 입력 상자 만들기
        timer_frame = ttk.Frame(root)
        timer_frame.pack(pady=(12, 4))
        ttk.Label(timer_frame, text="제한 시간(초):").pack(side=tk.LEFT, padx=4)
        
        self.time_entry = ttk.Entry(timer_frame, width=5)
        self.time_entry.insert(0, "10") # 사용자가 바꿀 수 있게 기본값 10초 설정
        self.time_entry.pack(side=tk.LEFT, padx=4)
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

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

        #단어가 화면에 뜰 때의 시간을 스톱워치처럼 기록
        self.start_time = time.time()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        # 얼마나 걸렸는지 계산 (현재시간 - 시작시간)
        elapsed_time = time.time() - self.start_time
        #입력창에 적힌 제한 시간 가져오기 (문자를 숫자로 변환)
        time_limit = int(self.time_entry.get())

        user_input = self.answer_entry.get()
        #정답 확인보다 시간 초과를 먼저 검사합니다
        if elapsed_time > time_limit:
            self.feedback_var.set(f"시간 초과! ({int(elapsed_time)}초 걸림) 정답: {self.current.meaning}")
        elif check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
