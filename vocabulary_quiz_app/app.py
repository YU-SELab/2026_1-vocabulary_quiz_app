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

        #스타일 설정
        self.style = ttk.Style()
        self.style.configure("Success.TLabel", foreground="green",font=("NanumGothic", 12,"bold"))
        self.style.configure("Danger.TLabel", foreground="red",font=("NanumGothic", 12,"bold"))

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        #공간 확장
        root.geometry("420x340") 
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

        #피드백 레이블에 style 적용을 위해 변수 할당
        self.feedback_label = ttk.Label(root, textvariable=self.feedback_var)
        self.feedback_label.pack(pady=8)

        ttk.Label(root, textvariable=self.score_var).pack()

        root.bind("<Return>", self.handle_enter) #엔터키 이벤트 바인딩

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.feedback_label.configure(style="TLabel") #피드백 레이블 스타일 초기화"
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get().strip()  # 입력값 양쪽 공백 제거
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            self.feedback_label.configure(style="Success.TLabel")  #정답 스타일 적용
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            self.feedback_label.configure(style="Danger.TLabel")  #오답 스타일 적용
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    #엔터키 입력 처리 핸들러
    def handle_enter(self,event) -> None:
        if not self.checked:                #채점 전이면 채점 진행
            self.check_current()
        else:                               #이미 채점이 되어있으면 다음 단어로 이동
            self.next_word()