from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    MistakeTracker,
)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.tracker = MistakeTracker()   # 오답 횟수를 세는 추적기
        self.review_mode = False          # 지금 복습 모드인지 여부

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("440x340")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.review_var = tk.StringVar(value="복습 목록: 없음")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.review_button = ttk.Button(
            buttons, text="복습 모드", command=self.toggle_review
        )
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()
        ttk.Label(root, textvariable=self.review_var).pack(pady=(4, 0))

        self.next_word()

    def next_word(self) -> None:
        # 복습 모드면 오답 단어 중에서(많이 틀린 게 더 자주), 아니면 전체 단어에서 뽑는다
        if self.review_mode:
            self.current = self.tracker.pick(self.rng)
        else:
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
            if self.review_mode:
                # 복습에서 맞히면 오답 횟수 -1 (0이 되면 추적기가 알아서 제거)
                self.tracker.reduce(self.current)
                left = self.tracker.count_of(self.current)
                if left > 0:
                    self.feedback_var.set(f"정답! 이 단어 아직 {left}번 더 맞혀야 해요.")
                else:
                    self.feedback_var.set("정답! 이 단어 복습 완료 🎉")
            else:
                self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            # 일반 모드에서 틀렸을 때만 오답 횟수 +1
            if not self.review_mode:
                self.tracker.add(self.current)

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.review_var.set(f"복습 목록: {self.tracker.summary()}")
        self.check_button.state(["disabled"])

        # 복습 중에 오답 목록이 다 비면 일반 모드로 자동 복귀
        if self.review_mode and self.tracker.size() == 0:
            self.review_mode = False
            self.review_button.config(text="복습 모드")
            self.feedback_var.set("모든 오답 단어 정복! 일반 모드로 돌아갑니다.")

    def toggle_review(self) -> None:
        # 켜려는데 복습할 단어가 없으면 안내만 하고 끝낸다
        if not self.review_mode and self.tracker.size() == 0:
            self.feedback_var.set("아직 틀린 단어가 없어요.")
            return
        self.review_mode = not self.review_mode
        self.review_button.config(
            text="일반 모드" if self.review_mode else "복습 모드"
        )
        self.next_word()
