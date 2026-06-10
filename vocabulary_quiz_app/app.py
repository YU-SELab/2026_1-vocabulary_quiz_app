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
        self.incorrect_words: list[Word] = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("450x360")
        root.resizable(False, False)

        # 퀴즈 모드 변수 설정
        self.quiz_mode = tk.IntVar(value=0)

        # 상단 퀴즈 모드 선택 라디오 버튼
        mode_frame = ttk.LabelFrame(root, text=" 퀴즈 모드 선택 ")
        mode_frame.pack(pady=(10, 5), padx=10, fill=tk.X)
        
        ttk.Radiobutton(mode_frame, text="영어 보고 뜻 맞추기 (영 ➔ 한)", variable=self.quiz_mode, value=0, command=self.refresh_display).pack(side=tk.LEFT, padx=15, pady=5)
        ttk.Radiobutton(mode_frame, text="뜻 보고 영어 맞추기 (한 ➔ 영)", variable=self.quiz_mode, value=1, command=self.refresh_display).pack(side=tk.LEFT, padx=15, pady=5)

        ttk.Label(root, text="문제").pack(pady=(10, 4))
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        # 버튼 영역 (채점, 다음만 배치)
        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        # 텍스트 변수 생성 후 화면 레이블 배치 (순서 버그 해결!)
        self.feedback_var = tk.StringVar(value="")
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        
        self.score_var = tk.StringVar(value="Score: 0/0")
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def refresh_display(self) -> None:
        if self.current is None:
            return
        if self.quiz_mode.get() == 0:
            self.word_var.set(self.current.term)
        else:
            self.word_var.set(self.current.meaning)

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.refresh_display()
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
        user_input = self.answer_entry.get().strip()
        
        if self.quiz_mode.get() == 0:
            is_correct = check_answer(self.current, user_input)
            correct_ans = self.current.meaning
        else:
            is_correct = user_input.lower() == self.current.term.lower()
            correct_ans = self.current.term
        
        if is_correct:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {correct_ans}")
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])