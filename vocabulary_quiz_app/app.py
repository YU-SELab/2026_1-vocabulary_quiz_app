from __future__ import annotations

import random
import tkinter as tk
from tkinter import font, ttk

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:

    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  # ★ 타이머 관리를 위해 root 객체를 인스턴스 변수로 저장
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # ★ 타이머 관련 변수 초기화 (제한 시간 5초)
        self.time_limit = 5
        self.time_left = self.time_limit
        self.timer_job: str | None = None  # 현재 실행 중인 after 예약 작업을 추적

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")  # ★ 타이머 표시를 위해 세로 크기를 280에서 320으로 약간 확장
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.timer_var = tk.StringVar(
            value=f"남은 시간: {self.time_limit}초"
        )  # ★ 타이머 텍스트 변수

        # ★ [추가] 타이머 레이블 배치 (상단에 빨간색 글씨로 강조)
        ttk.Label(
            root, textvariable=self.timer_var, font=("NanumGothic", 12, "bold")
        ).pack(pady=(10, 0))

        ttk.Label(root, text="영단어").pack(pady=(10, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        # 엔터 키를 눌렀을 때도 채점이 작동하도록 바인딩 (사용자 편의성 증가)
        self.answer_entry.bind("<Return>", lambda event: self.check_current())

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(
            buttons, text="채점", command=self.check_current
        )
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        # ★ 새로운 문제로 넘어갈 때 기존 타이머가 작동 중이었다면 정지
        if self.timer_job:
            self.root.after_cancel(self.timer_job)

        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.state(["!disabled"])  # 엔트리창 활성화
        self.answer_entry.focus()

        # ★ 타이머 카운트다운 리셋 및 시작
        self.time_left = self.time_limit
        self.timer_var.set(f"남은 시간: {self.time_left}초")
        self.update_timer()

    def update_timer(self) -> None:
        """1초마다 호출되어 남은 시간을 줄이고 화면을 갱신하는 함수"""
        if self.checked:  # 이미 사용자가 채점 버튼을 눌렀다면 타이머 중지
            return

        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(f"남은 시간: {self.time_left}초")
            # 1000ms(1초) 후에 자기 자신(update_timer)을 다시 호출하도록 예약
            self.timer_job = self.root.after(1000, self.update_timer)
        else:
            # 시간이 0초가 되면 강제로 오답 처리 프로세스 작동
            self.time_out()

    def time_out(self) -> None:
        """시간 초과 시 호출되는 함수"""
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1

        self.feedback_var.set(
            f"시간 초과! 오답입니다. 정답: {self.current.meaning}"
        )
        self.score_var.set(f"Score: {self.score}/{self.total}")

        self.check_button.state(["disabled"])
        self.answer_entry.state(["disabled"])  # 시간 초과 시 입력 창 막기

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return

        # ★ 사용자가 시간 내에 채점하면 백그라운드 타이머 예약 취소
        if self.timer_job:
            self.root.after_cancel(self.timer_job)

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
