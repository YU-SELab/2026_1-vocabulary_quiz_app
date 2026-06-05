from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
from vocabulary_quiz_app.wrong_note import WrongNoteStore

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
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
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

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
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

 def open_wrong_notes(self) -> None:
        win = tk.Toplevel(self.root)
        win.title("오답노트")
        win.geometry("680x420")

        cols = ("term", "meaning", "last_answer", "count", "last_wrong_at")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        headers = {
            "term": ("단어", 120),
            "meaning": ("뜻", 160),
            "last_answer": ("최근 오답 입력", 140),
            "count": ("틀린 횟수", 80),
            "last_wrong_at": ("최근 시각", 150),
        }
        for c, (h, w) in headers.items():
            tree.heading(c, text=h)
            anchor = tk.CENTER if c == "count" else tk.W
            tree.column(c, width=w, anchor=anchor)

        for item in self.store.items():
            tree.insert(
                "",
                tk.END,
                iid=item["term"],
                values=(
                    item["term"],
                    item["meaning"],
                    item.get("last_user_answer", ""),
                    item["wrong_count"],
                    item.get("last_wrong_at", ""),
                ),
            )
        tree.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        btns = ttk.Frame(win)
        btns.pack(pady=6)

        def delete_selected() -> None:
            for iid in tree.selection():
                self.store.remove(iid)
                tree.delete(iid)

        def clear_all() -> None:
            if messagebox.askyesno(
                "확인", "전체 오답노트를 삭제할까요?", parent=win
            ):
                self.store.clear()
                for iid in tree.get_children():
                    tree.delete(iid)

        ttk.Button(btns, text="선택 삭제", command=delete_selected).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(btns, text="전체 삭제", command=clear_all).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(btns, text="닫기", command=win.destroy).pack(
            side=tk.LEFT, padx=6
        )

