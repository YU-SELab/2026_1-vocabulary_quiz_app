from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox # 팝업창을 위해 추가했습니다.

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.word_list = [] # 단어를 저장할 리스트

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

        self.next_word()

    def next_word(self) -> None:

        if not self.word_list:
            if self.total > 0: # 안 쓰면 앱 실행하자마자 해당 조건문에 걸려 오류 발생

                # 팝업창 생성
                restart = messagebox.askyesno("학습 완료", "모든 단어를 학습했습니다.\n재시작하시겠습니까?")
                if restart:
                    self.score = 0
                    self.total = 0
                    self.score_var.set("Score: 0/0")
                else:
                    self.word_var.set("학습 종료")
                    self.feedback_var.set("수고하셨습니다!")
                    self.answer_entry.state(["disabled"]) # 단어 입력창 없애기
                    self.check_button.state(["disabled"])
                    return

	    # 단어장 전체를 랜덤 순으로 복사한다. 단, 원본 훼손을 방지함
            self.word_list = list(self.words)
            self.rng.shuffle(self.word_list)

	# 기존 코드는 self.current = draw_word(self.words, self.rng)였습니다.
	# list 맨 끝에서 단어를 뽑아냄으로써 중복 출제를 막음
        self.current = self.word_list.pop()
        self.word_var.set(self.current.term)
        self.answer_entry.state(["!disabled"]) # 단어 입력창 다시 생성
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
