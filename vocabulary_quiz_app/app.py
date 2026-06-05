# vocabulary_quiz_app/app.py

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

        # 단어별 예문 데이터베이스
        self.example_db = {
            "apple": "I eat an apple every morning.",
            "book": "She is reading a book.",
            "chair": "Please sit on the chair.",
            "door": "Please close the door.",
            "flower": "The flower is beautiful.",
            "friend": "He is my best friend.",
            "music": "I love listening to music.",
            "school": "I go to school by bus.",
            "summer": "I like summer very much.",
            "water": "Please drink some water."
        }

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x380")
        root.resizable(False, False)

        # 난이도 선택 기능 (Normal 포함)
        ttk.Label(root, text="난이도 선택:").pack(pady=(10, 0))
        self.level_combo = ttk.Combobox(root, values=["All", "Easy", "Normal", "Hard"], state="readonly")
        self.level_combo.current(0)
        self.level_combo.pack(pady=5)
        
        self.level_label = ttk.Label(root, text="단어 난이도: [ All ]", foreground="purple")
        self.level_label.pack(pady=5)

        # 영단어 출력
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        ttk.Label(root, text="영단어").pack(pady=(10, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        # 예문 출력 레이블
        self.example_label = ttk.Label(root, text="", font=("NanumGothic", 11), foreground="gray")
        self.example_label.pack(pady=10)

        # 입력창 및 버튼
        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=10, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        
        # 예문 업데이트
        example = self.example_db.get(self.current.term, "예문이 없습니다.")
        self.example_label.config(text=example)
        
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
        
