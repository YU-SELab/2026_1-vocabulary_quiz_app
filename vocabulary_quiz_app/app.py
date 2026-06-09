from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from quiz_logic import Word, check_answer, draw_word


class WrongNoteWindow(tk.Toplevel):
    def __init__(self, parent: tk.Tk, app: "VocabularyQuizApp") -> None:
        super().__init__(parent)
        self.app = app
        self.title("오답 노트")
        self.geometry("420x320")
        self.resizable(False, False)
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=12, pady=(12, 6))
        ttk.Label(header, text="오답 노트", font=("NanumGothic", 13)).pack(side=tk.LEFT)
        ttk.Button(
            header, text="초기화", command=self._clear
        ).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(
            header, text="오답만 풀기", command=self._retry_wrong
        ).pack(side=tk.RIGHT)

        cols = ("term", "meaning", "count")
        self.tree = ttk.Treeview(
            self, columns=cols, show="headings", selectmode="none"
        )
        self.tree.heading("term",    text="단어")
        self.tree.heading("meaning", text="뜻")
        self.tree.heading("count",   text="오답 횟수")
        self.tree.column("term",    width=150)
        self.tree.column("meaning", width=180)
        self.tree.column("count",   width=80, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        self.status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.status_var).pack(pady=(0, 8))

        self._refresh()

    def _refresh(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        notes = self.app.wrong_notes
        for word, cnt in sorted(notes.items(), key=lambda x: -x[1]):
            self.tree.insert("", tk.END, values=(word.term, word.meaning, f"{cnt}회"))

        total = len(notes)
        self.status_var.set(f"총 {total}개 단어")
        self.app._update_wrong_badge()

    def _clear(self) -> None:
        if not self.app.wrong_notes:
            return
        else: 
            self.app.wrong_notes.clear()
            self._refresh()

    def _retry_wrong(self) -> None:
        wrong_words = list(self.app.wrong_notes.keys())
        if not wrong_words:
            messagebox.showinfo("오답 없음", "오답 노트가 비어 있습니다.", parent=self)
            return
        self.app.start_session(wrong_words)
        self.destroy()


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.active_words = words
        self.wrong_notes: dict[Word, int] = {}

        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300")
        root.resizable(False, False)

        self.word_var     = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var    = tk.StringVar(value="Score: 0/0")
        self.badge_var    = tk.StringVar(value="오답 노트 (0)")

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
        ttk.Button(
            buttons, textvariable=self.badge_var, command=self._open_wrong_note
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def start_session(self, word_list: list[Word]) -> None:
        """주어진 단어 목록으로 퀴즈 세션을 새로 시작."""
        self.active_words = word_list
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.feedback_var.set("")
        self.next_word()

    def _open_wrong_note(self) -> None:
        win = WrongNoteWindow(self.root, self)
        win.grab_set()

    def _update_wrong_badge(self) -> None:
        self.badge_var.set(f"오답 노트 ({len(self.wrong_notes)})")

    def _record_wrong(self, word: Word) -> None:
        self.wrong_notes[word] = self.wrong_notes.get(word, 0) + 1
        self._update_wrong_badge()

    def next_word(self) -> None:
        self.current = draw_word(self.active_words, self.rng)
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
            self._record_wrong(self.current)
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])