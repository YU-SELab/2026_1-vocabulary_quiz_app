from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    expected_answer,
    prompt_text,
)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        # 출제 방향 상태. False: 영어->한국어, True: 한국어->영어.
        # 이 값 하나로 문제 표시(prompt_text)와 채점 기준(check_answer)이 함께 바뀐다.
        self.reverse = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("440x320")
        root.resizable(False, False)

        # 현재 출제 방향과 문제 라벨은 방향 전환 시 함께 갱신된다.
        self.direction_var = tk.StringVar(value="출제 방향: 영어 → 한국어")
        self.prompt_label_var = tk.StringVar(value="영단어")
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, textvariable=self.direction_var).pack(pady=(12, 0))
        ttk.Label(root, textvariable=self.prompt_label_var).pack(pady=(8, 4))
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
        ttk.Button(buttons, text="방향 전환", command=self.toggle_direction).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def toggle_direction(self) -> None:
        """출제 방향(영<->한)을 뒤집고 안내 라벨을 갱신한 뒤 새 문제를 낸다."""
        self.reverse = not self.reverse
        # reverse 상태에 맞춰 방향 안내와 문제 라벨 문구를 동기화한다.
        if self.reverse:
            self.direction_var.set("출제 방향: 한국어 → 영어")
            self.prompt_label_var.set("한국어 뜻")
        else:
            self.direction_var.set("출제 방향: 영어 → 한국어")
            self.prompt_label_var.set("영단어")
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        # 현재 출제 방향에 맞는 텍스트(영단어 또는 뜻)를 문제로 표시한다.
        self.word_var.set(prompt_text(self.current, self.reverse))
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
        # 채점도 출제 방향(self.reverse)을 그대로 넘겨 같은 기준으로 비교한다.
        if check_answer(self.current, user_input, self.reverse):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            # 오답일 때는 현재 방향에서의 정답을 보여준다.
            answer = expected_answer(self.current, self.reverse)
            self.feedback_var.set(f"오답입니다. 정답: {answer}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])