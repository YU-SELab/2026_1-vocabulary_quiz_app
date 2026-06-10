from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.wrong_words: list[Word] = []  # 오답 저장용
        self.rng = random.Random()
        
        # UI 설정
        self.setup_ui(root)
        
        # 상태 변수
        self.is_review_mode = False
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.next_word()

    def setup_ui(self, root: tk.Tk) -> None:
        root.title("영단어 퀴즈")
        root.geometry("420x350")
        
        self.word_var = tk.StringVar()
        self.feedback_var = tk.StringVar()
        self.score_var = tk.StringVar()
        self.mode_var = tk.StringVar(value="[일반 모드]")

        ttk.Label(root, textvariable=self.mode_var, font=("NanumGothic", 10)).pack(pady=5)
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack(pady=10)
        
        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=10)
        self.answer_entry.bind('<Return>', lambda event: self.check_current())

        buttons = ttk.Frame(root)
        buttons.pack(pady=10)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons, text="복습 모드", command=self.toggle_mode).pack(side=tk.LEFT, padx=5)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=10)
        ttk.Label(root, textvariable=self.score_var).pack()

    def toggle_mode(self) -> None:
        self.is_review_mode = not self.is_review_mode
        if self.is_review_mode and not self.wrong_words:
            self.feedback_var.set("복습할 오답이 없습니다.")
            self.is_review_mode = False
            return
        
        self.mode_var.set("[복습 모드]" if self.is_review_mode else "[일반 모드]")
        self.next_word()

    def next_word(self) -> None:
        target = self.wrong_words if self.is_review_mode else self.words
        if not target:
            self.feedback_var.set("더 이상 단어가 없습니다.")
            return
            
        self.current = draw_word(target, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked: return
        self.checked = True
        user_input = self.answer_entry.get()
        
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            # 복습 모드에서 맞추면 오답 목록에서 제거
            if self.is_review_mode and self.current in self.wrong_words:
                self.wrong_words.remove(self.current)
        else:
            self.feedback_var.set(f"오답! 정답: {self.current.meaning}")
            if self.current not in self.wrong_words:
                self.wrong_words.append(self.current)
        
        self.total += 1
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
