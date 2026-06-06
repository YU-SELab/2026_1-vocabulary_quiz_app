from __future__ import annotations

import random
import tkinter as tk

from tkinter import messagebox, ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.all_words = words  
        self.current_pool = words  
        self.wrong_words: list[Word] = []  
        self.is_wrong_words_mode = False  

        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")  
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

        # 모드 전환 버튼 (틀린 단어 <-> 전체 단어)
        self.mode_button = ttk.Button(
            root, text="틀린 단어", command=self.toggle_mode
        )
        self.mode_button.pack(pady=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        if not self.current_pool:
            self.word_var.set("학습할 단어가 없습니다.")
            return

        self.current = draw_word(self.current_pool, self.rng)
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
            # 틀린 단어가 목록에 없는 경우에만 추가
            if self.current not in self.wrong_words:
                self.wrong_words.append(self.current)

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def toggle_mode(self) -> None:
        """틀린 단어 모드와 전체 단어 모드를 토글합니다."""
        if not self.is_wrong_words_mode:
            # 틀린 단어 없을 때 틀린 단어 모드로 전환 시도 시
            if not self.wrong_words:
                messagebox.showinfo("안내", "아직 틀린 단어가 없습니다!")
                return

            self.is_wrong_words_mode = True
            self.current_pool = self.wrong_words
            self.mode_button.configure(text="전체 단어")
        else:
            # 틀린 단어 -> 전체 단어 모드로 전환
            self.is_wrong_words_mode = False
            self.current_pool = self.all_words
            self.mode_button.configure(text="틀린 단어")
            self.wrong_words.clear()

        # 모드 변경 시 점수 스코어를 0/0으로 초기화
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")

        # 새 모드의 단어 풀에서 다음 문제 출제
        self.next_word()
