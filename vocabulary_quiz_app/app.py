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

        # ---------------------------
        # 자신감 체크 기능
        # ---------------------------
        self.confidence = None

        self.confident_count = 0
        self.confident_correct = 0

        self.unsure_count = 0
        self.unsure_correct = 0

        self.dontknow_count = 0
        self.dontknow_correct = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("500x380")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        self.confidence_var = tk.StringVar(
            value="자신감을 선택하세요"
        )

        ttk.Label(root, text="영단어").pack(pady=(16, 4))

        ttk.Label(
            root,
            textvariable=self.word_var,
            font=("NanumGothic", 24)
        ).pack()

        # ---------------------------
        # 자신감 선택 버튼
        # ---------------------------
        confidence_frame = ttk.Frame(root)
        confidence_frame.pack(pady=8)

        ttk.Button(
            confidence_frame,
            text="😎 자신 있음",
            command=lambda: self.set_confidence("confident")
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            confidence_frame,
            text="🤔 애매함",
            command=lambda: self.set_confidence("unsure")
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            confidence_frame,
            text="😨 모르겠음",
            command=lambda: self.set_confidence("dontknow")
        ).pack(side=tk.LEFT, padx=3)

        ttk.Label(
            root,
            textvariable=self.confidence_var
        ).pack()

        self.answer_entry = ttk.Entry(
            root,
            font=("NanumGothic", 14)
        )
        self.answer_entry.pack(
            pady=12,
            ipadx=6,
            ipady=4
        )

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)

        self.check_button = ttk.Button(
            buttons,
            text="채점",
            command=self.check_current
        )
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="다음",
            command=self.next_word
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="학습 통계",
            command=self.show_statistics
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(
            root,
            textvariable=self.feedback_var
        ).pack(pady=8)

        ttk.Label(
            root,
            textvariable=self.score_var
        ).pack()

        self.next_word()

    # ---------------------------
    # 자신감 선택
    # ---------------------------
    def set_confidence(self, level):
        self.confidence = level

        if level == "confident":
            self.confidence_var.set("😎 자신 있음 선택")

        elif level == "unsure":
            self.confidence_var.set("🤔 애매함 선택")

        else:
            self.confidence_var.set("😨 모르겠음 선택")

    # ---------------------------
    # 다음 문제
    # ---------------------------
    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)

        self.word_var.set(self.current.term)

        self.answer_entry.delete(0, tk.END)

        self.feedback_var.set("")

        self.confidence = None

        self.confidence_var.set(
            "자신감을 선택하세요"
        )

        self.checked = False

        self.check_button.state(["!disabled"])

        self.answer_entry.focus()

    # ---------------------------
    # 채점
    # ---------------------------
    def check_current(self) -> None:

        if self.current is None or self.checked:
            return

        if self.confidence is None:
            self.feedback_var.set(
                "먼저 자신감을 선택하세요!"
            )
            return

        self.checked = True
        self.total += 1

        user_input = self.answer_entry.get()

        if self.confidence == "confident":
            self.confident_count += 1

        elif self.confidence == "unsure":
            self.unsure_count += 1

        elif self.confidence == "dontknow":
            self.dontknow_count += 1

        correct = check_answer(
            self.current,
            user_input
        )

        if correct:

            self.score += 1

            if self.confidence == "confident":
                self.confident_correct += 1

            elif self.confidence == "unsure":
                self.unsure_correct += 1

            elif self.confidence == "dontknow":
                self.dontknow_correct += 1

            self.feedback_var.set(
                "정답입니다!"
            )

        else:

            self.feedback_var.set(
                f"오답입니다. 정답: {self.current.meaning}"
            )

        self.score_var.set(
            f"Score: {self.score}/{self.total}"
        )

        self.check_button.state(["disabled"])

    # ---------------------------
    # 학습 통계 창
    # ---------------------------
    def show_statistics(self):

        window = tk.Toplevel()

        window.title("학습 통계")
        window.geometry("350x280")

        text = tk.Text(window)

        text.pack(fill="both", expand=True)

        text.insert(
            "end",
            "=== 자신감별 정답률 ===\n\n"
        )

        text.insert(
            "end",
            f"😎 자신 있음\n"
            f"선택 횟수 : {self.confident_count}\n"
            f"정답 횟수 : {self.confident_correct}\n\n"
        )

        text.insert(
            "end",
            f"🤔 애매함\n"
            f"선택 횟수 : {self.unsure_count}\n"
            f"정답 횟수 : {self.unsure_correct}\n\n"
        )

        text.insert(
            "end",
            f"😨 모르겠음\n"
            f"선택 횟수 : {self.dontknow_count}\n"
            f"정답 횟수 : {self.dontknow_correct}\n"
        )