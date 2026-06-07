from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words

        # 중복 출제를 막기 위해 남은 단어만 따로 관리하는 리스트를 생성한다.
        self.remaining_words = list(words)
        
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = len(words)

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value=f"진행도: 0/{self.total}")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)

        # 퀴즈가 끝났을 때 '다음' 버튼 비활성화 구현을 위해 버튼을 self.next_button 변수에 저장한다.
        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        # 남은 단어가 없으면 게임을 끝낸다.
        if not self.remaining_words:
            self.word_var.set("퀴즈 종료!")
            self.feedback_var.set("모든 단어 학습 완료!")
       
        # 입력창과 버튼들을 모두 비활성화시켜서 게임을 멈춘다.
            self.answer_entry.state(["disabled"]) 
            self.check_button.state(["disabled"])
            self.next_button.state(["disabled"])
            return
        
        # 남은 단어 중 무작위로 하나를 뽑게 수정하였다.
        self.current = draw_word(self.remaining_words, self.rng)

        # 방금 뽑은 단어를 리스트에서 일단 삭제한다. 
        self.remaining_words.remove(self.current)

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
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            
            #틀린 단어는 다시 풀어야 하니 남은 단어 리스트 맨 끝에 다시 넣는다.
            self.remaining_words.append(self.current)
            
        self.score_var.set(f"진행도: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
