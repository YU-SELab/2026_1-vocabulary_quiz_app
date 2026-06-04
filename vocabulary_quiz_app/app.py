from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word, 
    check_answer, 
    draw_word, 
    save_score_to_file, 
    load_highest_score
)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        
        # [Custom Timer Features]
        self.time_limit = 10
        self.time_left = self.time_limit
        self.timer_id = None
        
        # 연속 정답 콤보 및 스페셜 스코어 변수
        self.combo_count = 0
        self.special_score = 0 

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz - Premium Edition")
        root.geometry("450x360") 
        root.resizable(False, False)

        root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.word_var = tk.StringVar(value="Loading...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0 (Bonus: 0)")
        self.high_score_var = tk.StringVar(value=load_highest_score())
        self.timer_var = tk.StringVar(value=f"Time Left: {self.time_left}s")
        self.combo_var = tk.StringVar(value="Combo: Next level awaits!")

        # UI Layout
        ttk.Label(root, textvariable=self.high_score_var, foreground="gray").pack(pady=(8, 0))
        ttk.Label(root, textvariable=self.timer_var, font=("NanumGothic", 14, "bold"), foreground="red").pack(pady=4)
        ttk.Label(root, textvariable=self.combo_var, font=("NanumGothic", 11, "italic"), foreground="#E67E22").pack()

        ttk.Label(root, text="English Word").pack(pady=(4, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        # [차별화 기능] 입력창에서 엔터 키(<Return>)를 누르면 스마트 핸들러 함수 실행
        self.answer_entry.bind("<Return>", self.handle_enter)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="Check", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="Next", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var, font=("NanumGothic", 11, "bold")).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    # [NEW] 엔터 키 입력 시 상황에 맞게 채점 또는 다음 문제로 넘겨주는 스마트 핸들러
    def handle_enter(self, event: tk.Event) -> None:
        if not self.checked:
            # 아직 채점 전이라면 채점 진행
            self.check_current()
        else:
            # 이미 채점이 끝난 상태(오답 피드백 보는 중)라면 다음 문제로 이동
            self.next_word()

    def next_word(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)

        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        
        self.time_left = self.time_limit
        self.timer_var.set(f"Time Left: {self.time_left}s")
        self.update_timer()

    def update_timer(self) -> None:
        if self.checked:
            return 
        
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(f"Time Left: {self.time_left}s")
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.checked = True
            self.total += 1
            self.combo_count = 0 
            self.combo_var.set("Combo Broken by Time Out! 😢")
            self.feedback_var.set(f"Time Out! Answer: {self.current.meaning}")
            self.score_var.set(f"Score: {self.score}/{self.total} (Bonus: {self.special_score})")
            self.check_button.state(["disabled"])

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
        self.total += 1
        user_input = self.answer_entry.get()
        
        if check_answer(self.current, user_input):
            self.score += 1
            self.combo_count += 1
            
            if self.time_left >= 5 and self.combo_count >= 2:
                bonus_points = self.combo_count * 10
                self.special_score += bonus_points
                self.feedback_var.set(f"🔥 Speed Combo! +{bonus_points} Bonus Points!")
                self.combo_var.set(f"✨ Super Streak: {self.combo_count} Perfect Combo!!")
            else:
                self.feedback_var.set("Correct Answer! Good job!")
                self.combo_var.set(f"Current Combo: {self.combo_count} 🔥")
        else:
            self.combo_count = 0
            self.feedback_var.set(f"Incorrect. Answer: {self.current.meaning}")
            self.combo_var.set("Combo Reset! Try again.")
            
        self.score_var.set(f"Score: {self.score}/{self.total} (Bonus: {self.special_score})")
        self.check_button.state(["disabled"])

    def on_close(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
        save_score_to_file(self.score, self.total)
        self.root.destroy()