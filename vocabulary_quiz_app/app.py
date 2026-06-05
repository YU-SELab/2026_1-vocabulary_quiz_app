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

        # + 연속 정답 시스템
        self.streak = 0  # 현재 연속 정답 횟수
        self.best_streak = 0  # 최고 연속 정답 기록

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # + UI: streak 표시용 변수
        self.streak_var = tk.StringVar(
            value="Streak: 0 | Best: 0"
        )

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(
            root,
            textvariable=self.word_var,
            font=("NanumGothic", 24),
        ).pack()

        self.answer_entry = ttk.Entry(
            root,
            font=("NanumGothic", 14),
        )
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)

        self.check_button = ttk.Button(
            buttons,
            text="채점",
            command=self.check_current,
        )
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="다음",
            command=self.next_word,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(
            root,
            textvariable=self.feedback_var,
        ).pack(pady=8)

        ttk.Label(
            root,
            textvariable=self.score_var,
        ).pack()

        # + UI: streak 출력
        ttk.Label(
            root,
            textvariable=self.streak_var,
        ).pack(pady=4)

        self.next_word()

    def update_streak_display(self) -> None:
        """
        추가 기능: 연속 정답 및 최고 기록 UI 업데이트
        """
        self.streak_var.set(
            f"Streak: {self.streak} | Best: {self.best_streak}"
        )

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

            # + streak 증가
            self.streak += 1

            # 최고 기록 갱신
            self.best_streak = max(
                self.best_streak,
                self.streak,
            )

            # streak 메시지 표시
            if self.streak >= 10:
                self.feedback_var.set(
                    f"정답입니다! {self.streak}연속 정답!"
                )
            elif self.streak >= 5:
                self.feedback_var.set(
                    f"정답입니다! {self.streak}연속 정답!"
                )
            elif self.streak >= 3:
                self.feedback_var.set(
                    f"정답입니다! {self.streak}연속 정답!"
                )
            else:
                self.feedback_var.set("정답입니다!")

        else:
            # + streak 초기화
            self.streak = 0

            self.feedback_var.set(
                f"오답입니다. 정답: {self.current.meaning}"
            )

        self.score_var.set(
            f"Score: {self.score}/{self.total}"
        )

        # + streak UI 갱신
        self.update_streak_display()

        self.check_button.state(["disabled"])