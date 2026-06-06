from __future__ import annotations

from logging import root
import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
#단어 추가 기능을 위해 WORDS_FILE 경로 설정
from pathlib import Path

WORDS_FILE = Path(__file__).parent.parent / "words.txt"


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("500x400")#UI 크기 증가
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        #단어 추가 기능
        ttk.Label(root, text="새 영단어").pack()
        self.new_term_entry = ttk.Entry(root)
        self.new_term_entry.pack(pady=2)
        ttk.Label(root, text="뜻").pack()
        self.new_meaning_entry = ttk.Entry(root)
        self.new_meaning_entry.pack(pady=2)
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        #단어 추가 기능 버튼
        ttk.Button(buttons, text="단어 추가", command=self.add_word).pack(side=tk.LEFT, padx=6)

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

    #단어 추가 기능 함수
    def add_word(self) -> None:
        print("add_word 실행")
        term = self.new_term_entry.get().strip()
        meaning = self.new_meaning_entry.get().strip()

        if not term or not meaning:
            self.feedback_var.set("단어와 뜻을 모두 입력하세요.")
            return
        
        #단어 중복 체크
        for word in self.words:
            if word.term.lower() == term.lower():
                self.feedback_var.set("이미 존재하는 단어입니다.")
                return

        self.words.append(
            Word(term=term, meaning=meaning)
        )
        #단어 추가 후 저장을 위한 기능
        self.save_word(term, meaning)

        self.feedback_var.set(
            f"'{term}' 단어가 추가되었습니다."
        )

        self.new_term_entry.delete(0, tk.END)
        self.new_meaning_entry.delete(0, tk.END)

    #words.txt 파일에 새로운 단어를 저장하는 함수 호출
    def save_word(self, term: str, meaning: str) -> None: 
        with open(WORDS_FILE,"a", encoding="utf-8") as f:
            f.write(f"{term},{meaning}\n")