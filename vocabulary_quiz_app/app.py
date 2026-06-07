from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

KOR_TO_ENG = 1  # 뜻 보고 영어 맞추기
ENG_TO_KOR = 2  # 영어 보고 뜻 맞추기

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word], mode: int, on_menu_callback: callable) -> None:
        self.root = root
        self.words = words
        self.mode = mode
        self.on_menu_callback = on_menu_callback 
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        title = "스펠링 맞추기" if mode == KOR_TO_ENG else "뜻 맞추기"
        self.root.title(title)
        self.root.geometry("420x350")
        self.root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        self._setup_ui()
        self.next_word()

    def _setup_ui(self):
        if self.mode == KOR_TO_ENG:
            ttk.Label(self.main_frame, text="뜻").pack(pady=(16, 4))
        else:
            ttk.Label(self.main_frame, text="영단어").pack(pady=(16, 4))
        
        ttk.Label(self.main_frame, textvariable=self.word_var, font=("NanumGothic", 24)).pack()
        
        self.answer_entry = ttk.Entry(self.main_frame, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons_frame = ttk.Frame(self.main_frame)
        buttons_frame.pack(pady=6)
        self.check_button = ttk.Button(buttons_frame, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons_frame, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        ttk.Label(self.main_frame, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(self.main_frame, textvariable=self.score_var).pack()

        ttk.Button(self.main_frame, text="메뉴로 돌아가기", command=self.on_menu_callback).pack(side=tk.BOTTOM, pady=15)

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        
        if self.mode == KOR_TO_ENG:
            self.word_var.set(self.current.meaning)
        else:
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

        if self.mode == KOR_TO_ENG:
            # 스펠링 맞추기
            is_correct = check_answer(self.current, user_input, target_type="term")
            correct_ans = self.current.term
        else:
            # 뜻 맞추기
            is_correct = check_answer(self.current, user_input, target_type="meaning")
            correct_ans = self.current.meaning
            
        if is_correct:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {correct_ans}")
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])



class MainApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.show_main_menu()

    def show_main_menu(self) -> None:
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title("Vocabulary Quiz")
        self.root.geometry("420x280")

        container = ttk.Frame(self.root)
        container.pack(expand=True)

        ttk.Label(container, text="게임 선택하기", font=("NanumGothic", 16, "bold")).pack(pady=20)

        ttk.Button(container, text="스펠링 맞추기", width=25,
                   command=lambda: self.start_quiz(KOR_TO_ENG)).pack(pady=5)

        ttk.Button(container, text="뜻 맞추기", width=25,
                   command=lambda: self.start_quiz(ENG_TO_KOR)).pack(pady=5)

    def start_quiz(self, mode: int) -> None:
        for widget in self.root.winfo_children():
            widget.destroy()
            
        VocabularyQuizApp(self.root, self.words, mode, self.show_main_menu)