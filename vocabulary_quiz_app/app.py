from __future__ import annotations

import random
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
from .quiz_logic import ReviewTracker


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.tracker = ReviewTracker()
        self.review_mode = False
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340")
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
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        # ▼ 추가 기능 버튼 (반드시 __init__ 안에서 생성)
        extra = ttk.Frame(root)
        extra.pack(pady=4)
        ttk.Button(extra, text="🔁 틀린 단어 복습", command=self.start_review).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(extra, text="📊 정답률 보기", command=self.show_stats).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        # 복습 모드면 오답 목록에서, 아니면 전체에서 출제
        if self.review_mode:
            if not self.tracker.has_review():
                self.review_mode = False
                self.feedback_var.set("복습 완료! 일반 모드로 돌아갑니다. 🎉")
                self.current = draw_word(self.words, self.rng)
            else:
                term, meaning = self.tracker.wrong_words[0]
                self.current = Word(term=term, meaning=meaning)
        else:
            self.current = draw_word(self.words, self.rng)

        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        if not self.review_mode:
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
        is_correct = check_answer(self.current, user_input)

        # ▼ tracker 기록 (기존 로직에 한 줄만 추가)
        self.tracker.record(self.current.term, self.current.meaning, is_correct)
        if self.review_mode and is_correct:
            self.tracker.remove_if_correct(self.current.term)

        if is_correct:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def start_review(self) -> None:
        if not self.tracker.has_review():
            messagebox.showinfo("복습 모드", "복습할 틀린 단어가 없습니다! 👍")
            return
        self.review_mode = True
        self.next_word()
        self.feedback_var.set(f"복습 모드 ({len(self.tracker.wrong_words)}개 남음)")

    def show_stats(self) -> None:
        messagebox.showinfo(
            "학습 통계",
            f"푼 문제: {self.tracker.total}개\n"
            f"맞힘: {self.tracker.correct}개\n"
            f"정답률: {self.tracker.accuracy()}%\n"
            f"복습할 단어: {len(self.tracker.wrong_words)}개",
        )