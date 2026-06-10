from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from typing import Any

from vocabulary_quiz_app.daily_challenge import (
    calculate_streak,
    get_daily_words,
    load_record,
    save_record,
    today_key,
)
from vocabulary_quiz_app.quiz_logic import Word, check_answer


class DailyChallengeWindow:
    def __init__(self, parent: tk.Tk, words: list[Word]) -> None:
        self.daily_words = get_daily_words(words)
        self.record = load_record()

        self.window = tk.Toplevel(parent)
        self.window.title("데일리 챌린지")
        self.window.geometry("420x360")
        self.window.resizable(False, False)
        self.window.grab_set()

        self._build_header()
        ttk.Separator(self.window, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=16, pady=(0, 8))

        today_result = self.record.get(today_key())
        if today_result:
            self._show_result(today_result)
        else:
            self._start_quiz()

    def _build_header(self) -> None:
        streak = calculate_streak(self.record)
        frame = ttk.Frame(self.window)
        frame.pack(fill=tk.X, padx=16, pady=(16, 8))
        ttk.Label(
            frame,
            text=f"오늘의 챌린지  ({today_key()})",
            font=("NanumGothic", 12, "bold"),
        ).pack(side=tk.LEFT)
        ttk.Label(
            frame,
            text=f"연속 {streak}일",
            font=("NanumGothic", 11),
        ).pack(side=tk.RIGHT)

    def _show_result(self, result: dict[str, Any]) -> None:
        score = int(result["score"])
        total = int(result["total"])
        pct = int(score / total * 100) if total else 0

        frame = ttk.Frame(self.window)
        frame.pack(expand=True)
        ttk.Label(frame, text="오늘 챌린지 완료!", font=("NanumGothic", 15, "bold")).pack(pady=(16, 8))
        ttk.Label(frame, text=f"점수: {score} / {total}", font=("NanumGothic", 13)).pack(pady=4)
        ttk.Label(frame, text=f"정답률: {pct}%", font=("NanumGothic", 13)).pack(pady=4)
        ttk.Label(frame, text="내일 또 도전해보세요!", font=("NanumGothic", 11)).pack(pady=(12, 0))
        ttk.Button(frame, text="닫기", command=self.window.destroy).pack(pady=16)

    def _start_quiz(self) -> None:
        self.current_idx = 0
        self.score = 0
        self.checked = False

        self.quiz_frame = ttk.Frame(self.window)
        self.quiz_frame.pack(fill=tk.BOTH, expand=True, padx=16)

        self.progress_var = tk.StringVar()
        ttk.Label(self.quiz_frame, textvariable=self.progress_var).pack(anchor=tk.W)

        self.word_var = tk.StringVar()
        ttk.Label(self.quiz_frame, textvariable=self.word_var, font=("NanumGothic", 22)).pack(pady=(8, 4))

        self.answer_entry = ttk.Entry(self.quiz_frame, font=("NanumGothic", 13))
        self.answer_entry.pack(pady=8, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", lambda _: self._next() if self.checked else self._check())

        btn_frame = ttk.Frame(self.quiz_frame)
        btn_frame.pack(pady=4)
        self.check_btn = ttk.Button(btn_frame, text="채점", command=self._check)
        self.check_btn.pack(side=tk.LEFT, padx=6)
        self.next_btn = ttk.Button(btn_frame, text="다음", command=self._next, state="disabled")
        self.next_btn.pack(side=tk.LEFT, padx=6)

        self.feedback_var = tk.StringVar()
        ttk.Label(self.quiz_frame, textvariable=self.feedback_var).pack(pady=6)

        self._load_word()

    def _load_word(self) -> None:
        self.progress_var.set(f"{self.current_idx + 1} / {len(self.daily_words)}")
        self.word_var.set(self.daily_words[self.current_idx].term)
        self.feedback_var.set("")
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.focus()
        self.checked = False
        self.check_btn.state(["!disabled"])
        self.next_btn.state(["disabled"])
        is_last = self.current_idx == len(self.daily_words) - 1
        self.next_btn.config(text="결과 보기" if is_last else "다음")

    def _check(self) -> None:
        if self.checked:
            return
        self.checked = True
        word = self.daily_words[self.current_idx]
        if check_answer(word, self.answer_entry.get()):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {word.meaning}")
        self.check_btn.state(["disabled"])
        self.next_btn.state(["!disabled"])

    def _next(self) -> None:
        self.current_idx += 1
        if self.current_idx >= len(self.daily_words):
            self._finish()
        else:
            self._load_word()

    def _finish(self) -> None:
        self.record[today_key()] = {
            "completed": True,
            "score": self.score,
            "total": len(self.daily_words),
        }
        save_record(self.record)
        self.quiz_frame.destroy()
        self._show_result(self.record[today_key()])
