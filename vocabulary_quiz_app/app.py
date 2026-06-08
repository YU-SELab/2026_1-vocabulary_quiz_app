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
        
        # 추가: 타이머 관련 변수 초기화
        self.time_limit = 10
        self.time_left = self.time_limit
        self.timer_id: str | None = None
        self.root = root  # after 메서드 호출을 위해 root 저장

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300") # 타이머 라벨 추가를 위해 세로 길이 소폭 확장
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.timer_var = tk.StringVar(value=f"⏳ 남은 시간: {self.time_left}초") # 추가: 타이머 UI 변수

        # 추가: 최상단에 타이머 UI 표시
        ttk.Label(root, textvariable=self.timer_var, foreground="red", font=("NanumGothic", 11, "bold")).pack(pady=(12, 0))

        ttk.Label(root, text="영단어").pack(pady=(8, 4))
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
        # 추가: 다음 문제로 넘어갈 때 기존 타이머가 작동 중이면 취소
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        
        # 추가: 타이머 초기화 및 카운트다운 시작
        self.time_left = self.time_limit
        self.update_timer_display()
        self.run_timer()

    # 추가: 1초마다 남은 시간을 줄이는 재귀 함수
    def run_timer(self) -> None:
        if self.checked:
            return  # 이미 사용자가 답을 냈다면 카운트다운 중지
            
        if self.time_left > 0:
            self.time_left -= 1
            self.update_timer_display()
            self.timer_id = self.root.after(1000, self.run_timer)
        else:
            self.timeout()

    # 추가: 타이머 텍스트 갱신
    def update_timer_display(self) -> None:
        self.timer_var.set(f"⏳ 남은 시간: {self.time_left}초")

    # 추가: 시간 초과 시 오답 처리 로직
    def timeout(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        self.feedback_var.set(f"시간 초과! 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
            
        # 추가: 사용자가 답을 제출했으므로 타이머 정지
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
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