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
        #타이머 바와 요소들 추가
        self.timeId=None
        self.leftTime=5
        self.timer=tk.StringVar(value="Clock=5")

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

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()
        #타이머 라벨 추가
        ttk.Label(root, textvariable=self.timer).pack()
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        self.StartTimer()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        #채점 버튼 누르면 카운트다운 멈춤
        if self.timeId is not None:
            self.answer_entry.after_cancel(self.timeId)
            self.timeId = None

        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def StartTimer(self) -> None:
        #다음 문제로 이동할때 이전 타이머가 있으면 취소함
        if self.timeId is not None:
            self.answer_entry.after_cancel(self.timeId)
        #남은 시간 5초로 초기화후 시작
        self.leftTime = 5
        self.RealStart()
    
    def RealStart(self) -> None:
        #화면에 남은 시간 표시
        self.timer.set(f"{self.leftTime}")
        #시간이 0이 되면 더이상 시간 안잼
        if self.leftTime == 0:
            self.timeZero()
            return
        self.leftTime -= 1
        #1초후에 다시 RealStart 호출
        self.timeId = self.answer_entry.after(1000, self.RealStart)

    def timeZero(self) -> None:
        #이미 채점 후면 나감
        if self.checked:
            return
        #채점 된것으로 표시함
        self.checked = True
        #타이머 0초 되면 문제 푼것(틀린 거)으로 간주
        self.total += 1
        self.feedback_var.set(f"시간 초과됐습니다! 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        #타이머가 0되면 채점 버튼 못누르게 함
        self.check_button.state(["disabled"])