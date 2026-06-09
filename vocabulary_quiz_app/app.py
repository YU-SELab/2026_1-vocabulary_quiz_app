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

        #오답부분 저장할 리스트
        self.NotAnswer: list[Word]=[]
        #재시험 여부
        self.RetryMode=False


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
        #오답풀기 버튼 추가
        ttk.Button(buttons, text="오답풀기", command=self.NotAnswerMode).pack(
        side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        #재시험이면 오답 리스트에서 가져오고 아니면 전체 리스트에서 가져옴
        ListofWords = self.NotAnswer if self.RetryMode else self.words
        #다시 시험치는데 오답이 없으면 전체 리스트에서 가져옴
        self.current = draw_word(ListofWords, self.rng)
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
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            #일반 모드일때만 스코어 반영
            if not self.RetryMode:
                self.score += 1
                self.total += 1
            #재시험모드에서 정답 맞추면 오답 리스트에서 제거
            #오답 리스트가 비면 일반 모드로 바꿈
            else:
                self.NotAnswer.remove(self.current)
                if not self.NotAnswer:
                    self.RetryMode = False
                    self.feedback_var.set("오답을 모두 맞췄습니다! '다음'을 눌러 일반 모드로 돌아가세요.")
                    self.score_var.set(f"Score: {self.score}/{self.total}")
                    self.check_button.state(["disabled"])
                    return
            self.feedback_var.set("정답입니다!")
        #일반 모드에서 틀리면 스코어 반영하고 오답 리스트에 추가함
        #재시험에서 틀리면 스코어 반영 안하고 메시지만 표시
        else:
            if not self.RetryMode:
                self.total += 1
                if self.current not in self.NotAnswer:
                    self.NotAnswer.append(self.current)
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def NotAnswerMode(self) -> None:
        #오답 리스트 없으면 버튼 눌러도 반응 없고 오답 없다고 알림
        if not self.NotAnswer:
            self.feedback_var.set("오답 없음!")
            return
        #재시험 모드에서 재시험 버튼 누르면 반응 없고 지금 오답 모드라고 알림
        if self.RetryMode:
            self.feedback_var.set("지금 오답 모드입니다.")
            return
        #재시험 모드 가동
        self.RetryMode=True
        self.feedback_var.set("오답 문제 시작합니다")
        self.next_word()