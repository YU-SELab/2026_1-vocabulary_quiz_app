from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

COMBO_LEVELS = [
    None,
    ("1 COMBO",          "#f9a825",  0,  0),
    ("2 COMBO!",         "#fb8c00",  1,  0),
    ("3 COMBO!!",        "#e65100",  2, 800),
    ("4 COMBO!!!",       "#c62828",  3, 600),
    ("5 COMBO 🔥",       "#7b1fa2",  4, 500),
    ("6 COMBO 🔥🔥",     "#283593",  5, 400),
    ("7 COMBO ⚡",       "#006064",  6, 300),
    ("8 COMBO ⚡⚡",     "#1b5e20",  7, 250),
    ("9 COMBO 💥",       "#bf360c",  9, 180),
    ("MAX COMBO 🌈💥🔥", "#ff1744", 12, 100),
]


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.combo = 0

        self._blink_job: str | None = None
        self._shake_job: str | None = None
        self._blink_state = False
        self._blink_fg = ""
        self._blink_ms = 0
        self._shake_intensity = 0
        self._orig_x = 0
        self._orig_y = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.combo_var = tk.StringVar(value="")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", self._on_enter)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.combo_label = tk.Label(
            root,
            textvariable=self.combo_var,
            font=("NanumGothic", 20, "bold"),
            bg=root.cget("bg"),
            fg=root.cget("bg"),
            pady=4,
        )
        self.combo_label.pack(pady=4)

        self.next_word()

    def _on_enter(self, _event: tk.Event) -> None:
        if self.checked:
            self.next_word()
        else:
            self.check_current()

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
            self.combo = min(self.combo + 1, 10)
            self.feedback_var.set("정답입니다!")
            self._show_combo()
        else:
            self.combo = 0
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            self._clear_combo()

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def _show_combo(self) -> None:
        cfg = COMBO_LEVELS[self.combo]
        if cfg is None:
            self._clear_combo()
            return

        label_text, fg, shake, blink_ms = cfg
        self.combo_var.set(label_text)
        bg = self.root.cget("bg")
        self.combo_label.config(bg=bg, fg=fg)

        self._stop_blink()
        self._stop_shake()

        if blink_ms > 0:
            self._start_blink(fg, blink_ms)
        if shake > 0:
            self._start_shake(shake)

    def _clear_combo(self) -> None:
        self._stop_blink()
        self._stop_shake()
        self.combo_var.set("")
        bg = self.root.cget("bg")
        self.combo_label.config(bg=bg, fg=bg)

    def _start_blink(self, fg: str, ms: int) -> None:
        self._blink_fg = fg
        self._blink_ms = ms
        self._blink_state = True
        self._blink_step()

    def _blink_step(self) -> None:
        if not self._blink_ms:
            return
        bg = self.root.cget("bg")
        self.combo_label.config(
            fg=self._blink_fg if self._blink_state else bg
        )
        self._blink_state = not self._blink_state
        self._blink_job = self.root.after(self._blink_ms, self._blink_step)

    def _stop_blink(self) -> None:
        if self._blink_job is not None:
            self.root.after_cancel(self._blink_job)
            self._blink_job = None
        self._blink_ms = 0

    def _start_shake(self, intensity: int) -> None:
        self._shake_intensity = intensity
        self._orig_x = self.root.winfo_x()
        self._orig_y = self.root.winfo_y()
        self._shake_step(8)

    def _shake_step(self, remaining: int) -> None:
        if remaining <= 0 or self.combo == 0:
            self.root.geometry(f"+{self._orig_x}+{self._orig_y}")
            return
        dx = self.rng.randint(-self._shake_intensity, self._shake_intensity)
        dy = self.rng.randint(-self._shake_intensity, self._shake_intensity)
        self.root.geometry(f"+{self._orig_x + dx}+{self._orig_y + dy}")
        interval = max(16, 60 - self.combo * 5)
        self._shake_job = self.root.after(
            interval, lambda: self._shake_step(remaining - 1)
        )

    def _stop_shake(self) -> None:
        if self._shake_job is not None:
            self.root.after_cancel(self._shake_job)
            self._shake_job = None
        if self._orig_x or self._orig_y:
            self.root.geometry(f"+{self._orig_x}+{self._orig_y}")