from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, filter_words_by_difficulty

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.all_words = words
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        
        # 타이머 관련 변수 초기화
        self.time_left = 100
        self.timer_id = None

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x360") # UI 추가에 따른 창 크기 확장
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.difficulty_var = tk.StringVar(value="All")

        # 난이도 선택 UI 추가
        diff_frame = ttk.Frame(root)
        diff_frame.pack(pady=(10, 0))
        ttk.Label(diff_frame, text="난이도:").pack(side=tk.LEFT, padx=4)
        diff_combo = ttk.Combobox(diff_frame, textvariable=self.difficulty_var, values=["All", "Easy", "Hard"], state="readonly", width=8)
        diff_combo.pack(side=tk.LEFT)
        diff_combo.bind("<<ComboboxSelected>>", self.on_difficulty_change)

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()
        
        # 제한시간 프로그레스 바 추가
        self.progress = ttk.Progressbar(root, orient="horizontal", length=300, mode="determinate")
        self.progress.pack(pady=(10, 0))

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", lambda event: self.check_current()) # 엔터키 채점 지원

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.on_difficulty_change() # 초기화 및 첫 단어 로드

    def on_difficulty_change(self, event=None) -> None:
        # 난이도 변경 시 단어 목록 필터링
        self.words = filter_words_by_difficulty(self.all_words, self.difficulty_var.get())
        if not self.words:
            self.words = self.all_words
        self.next_word()

    def update_timer(self) -> None:
        if self.checked:
            return
        
        self.time_left -= 1
        self.progress["value"] = self.time_left
        
        if self.time_left <= 0:
            self.time_out()
        else:
            # 0.1초(100ms)마다 업데이트하여 부드러운 애니메이션 효과 (총 10초)
            self.timer_id = self.root.after(100, self.update_timer)

    def time_out(self) -> None:
        self.checked = True
        self.total += 1
        self.feedback_var.set(f"시간 초과! 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def next_word(self) -> None:
        # 기존 타이머 취소 방어 코드 (버그 유발 방지)
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        
        # 타이머 100(10초)으로 초기화 및 재실행
        self.time_left = 100
        self.progress["value"] = self.time_left
        self.timer_id = self.root.after(100, self.update_timer)
        
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        
        # 채점 시 타이머 중지
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)

        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])