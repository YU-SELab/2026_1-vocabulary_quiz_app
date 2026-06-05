from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

TOTAL_TIME = 60
RUNNER_FRAMES = ["🚶", "🏃"]


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.time_left = TOTAL_TIME
        self.frame_idx = 0
        self._timer_id: str | None = None
        self._next_id: str | None = None
        self.started = False
        self._pool: list[Word] = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x360")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="시작 버튼을 눌러주세요")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14), state="disabled")
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", self._on_enter)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        self.check_button.state(["disabled"])
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        self.start_button = ttk.Button(root, text="시작", command=self._start_game)
        self.start_button.pack(pady=4)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(root, textvariable=self.score_var).pack()

        timer_frame = ttk.Frame(root)
        timer_frame.pack(pady=(10, 4), fill=tk.X, padx=16)

        self.runner_label = ttk.Label(timer_frame, text=RUNNER_FRAMES[0], font=("NanumGothic", 16))
        self.runner_label.pack(side=tk.LEFT)

        self.progress_bar = ttk.Progressbar(timer_frame, maximum=TOTAL_TIME, value=TOTAL_TIME, length=330)
        self.progress_bar.pack(side=tk.LEFT, padx=(4, 0))

        self.time_label = ttk.Label(root, text=f"{TOTAL_TIME}초", font=("NanumGothic", 10))
        self.time_label.pack()

    def _start_game(self) -> None:
        self.started = True
        self.start_button.config(state="disabled")
        self.answer_entry.config(state="normal")
        self.check_button.state(["!disabled"])
        self.next_word()
        self._tick()

    def _tick(self) -> None:
        if self.time_left <= 0:
            self._end_game()
            return
        self.time_left -= 1
        self.progress_bar["value"] = self.time_left
        self.time_label.config(text=f"{self.time_left}초")
        self.frame_idx = (self.frame_idx + 1) % len(RUNNER_FRAMES)
        self.runner_label.config(text=RUNNER_FRAMES[self.frame_idx])
        self._timer_id = self.root.after(1000, self._tick)

    def _end_game(self) -> None:
        if self._next_id:
            self.root.after_cancel(self._next_id)
        self.answer_entry.config(state="disabled")
        self.check_button.state(["disabled"])
        self.runner_label.config(text="🏁")
        self.progress_bar["value"] = 0
        self.time_label.config(text="0초")
        self.word_var.set("시간 종료!")
        self.feedback_var.set("")
        self.score_var.set(f"최종 점수: {self.score}/{self.total}")

    def _on_enter(self, event=None) -> None:
        if not self.started:
            return
        if self.checked:
            self.next_word()
        else:
            self.check_current()
            self._next_id = self.answer_entry.after(500, self.next_word)

    def _draw_no_repeat(self) -> Word:
        if not self._pool:
            self._pool = list(self.words)
            self.rng.shuffle(self._pool)
        return self._pool.pop()

    def next_word(self) -> None:
        if self.time_left <= 0:
            return
        self.current = self._draw_no_repeat()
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
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])