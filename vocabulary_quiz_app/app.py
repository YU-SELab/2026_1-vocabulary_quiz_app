from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = list(words)  # 원본 단어 리스트 복사
        self.wrong_words: list[Word] = []  # [신규 추가] 틀린 단어를 기억할 주머니
        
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
        # 남아있는 단어가 없는 경우 오답 노트 검사
        if not self.words:
            if self.wrong_words:  # 틀린 단어 주머니에 단어가 있다면
                self.words = list(self.wrong_words)  # 시험지를 오답 주머니로 교체!
                self.wrong_words = []  # 다음 바퀴 복습을 위해 오답 주머니 비우기
            else:
                self.word_var.set("종료")
                self.check_button.state(["disabled"])
                return

        self.current = draw_word(self.words, self.rng)
        
        # [버그 해결 핵심] 출제된 단어는 목록에서 지워 중복 및 무한 루프 방지
        if self.current in self.words:
            self.words.remove(self.current)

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
            self.wrong_words.append(self.current)  # [신규 추가] 틀린 단어 기억하기
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])