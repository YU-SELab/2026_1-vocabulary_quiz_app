from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.memo_store import MemoStore
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.memo_store = MemoStore()

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x410")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.memo_status_var = tk.StringVar(value="")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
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

        # 메모 입력 영역은 현재 표시된 단어에 연결된다.
        ttk.Label(root, text="학습 메모").pack(pady=(14, 4))
        self.memo_text = tk.Text(root, height=3, width=36, font=("NanumGothic", 11))
        self.memo_text.pack(ipadx=4, ipady=4)
        ttk.Button(root, text="메모 저장", command=self.save_current_memo).pack(pady=6)
        ttk.Label(root, textvariable=self.memo_status_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        # 새 랜덤 단어가 표시될 때마다 해당 단어의 메모를 불러온다.
        self.load_current_memo()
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

    def load_current_memo(self) -> None:
        if self.current is None:
            return
        memo = self.memo_store.get_memo(self.current.term)
        self.memo_text.delete("1.0", tk.END)
        self.memo_text.insert("1.0", memo)
        self.memo_status_var.set("저장된 메모를 불러왔습니다." if memo else "")

    def save_current_memo(self) -> None:
        if self.current is None:
            return
        memo = self.memo_text.get("1.0", tk.END)
        self.memo_store.save_memo(self.current.term, memo)
        if memo.strip():
            self.memo_status_var.set(f"{self.current.term} 메모를 저장했습니다.")
        else:
            self.memo_status_var.set(f"{self.current.term} 메모를 삭제했습니다.")
