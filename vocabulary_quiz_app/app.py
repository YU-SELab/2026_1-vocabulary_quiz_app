from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from quiz_logic import Word, check_answer, draw_word


class AddWordWindow(tk.Toplevel):
    def __init__(self, parent: tk.Toplevel, on_save: callable) -> None:
        super().__init__(parent)
        self.on_save = on_save
        self.title("단어 추가")
        self.geometry("300x180")
        self.resizable(False, False)

        frame = ttk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)

        ttk.Label(frame, text="단어").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.term_entry = ttk.Entry(frame, width=24, font=("NanumGothic", 12))
        self.term_entry.grid(row=0, column=1, padx=(8, 0), pady=4)

        ttk.Label(frame, text="뜻").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.meaning_entry = ttk.Entry(frame, width=24, font=("NanumGothic", 12))
        self.meaning_entry.grid(row=1, column=1, padx=(8, 0), pady=4)

        self.error_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.error_var, foreground="red").grid(
            row=2, column=0, columnspan=2, pady=(4, 0)
        )

        ttk.Button(frame, text="저장", command=self._save).grid(
            row=3, column=0, columnspan=2, pady=(12, 0)
        )

        self.term_entry.focus()
        self.bind("<Return>", lambda _: self._save())
        self.grab_set()

    def _save(self) -> None:
        term    = self.term_entry.get().strip()
        meaning = self.meaning_entry.get().strip()
        if not term or not meaning:
            self.error_var.set("단어와 뜻을 모두 입력해 주세요.")
            return
        self.on_save(Word(term=term, meaning=meaning))
        self.destroy()


class WordbookWindow(tk.Toplevel):
    def __init__(self, parent: tk.Tk, app: "VocabularyQuizApp") -> None:
        super().__init__(parent)
        self.app = app
        self.title("단어장")
        self.geometry("420x360")
        self.resizable(False, False)

        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=12, pady=(12, 6))

        ttk.Label(header, text="단어장", font=("NanumGothic", 13)).pack(side=tk.LEFT)
        ttk.Button(header, text="단어 추가", command=self._open_add).pack(side=tk.RIGHT)

        cols = ("term", "meaning")
        self.tree = ttk.Treeview(
            self, columns=cols, show="headings", selectmode="browse"
        )
        self.tree.heading("term",    text="단어")
        self.tree.heading("meaning", text="뜻")
        self.tree.column("term",    width=180)
        self.tree.column("meaning", width=220)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        self.status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.status_var).pack(pady=(0, 8))

        self._refresh()
        self.grab_set()

    def _refresh(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        for word in self.app.words:
            self.tree.insert("", tk.END, values=(word.term, word.meaning))
        self.status_var.set(f"총 {len(self.app.words)}개 단어")

    def _open_add(self) -> None:
        AddWordWindow(self, self._add_word)

    def _add_word(self, word: Word) -> None:
        self.app.words.append(word)
        self._refresh()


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
        ttk.Button(header, text="초기화", command=self._clear).pack(side=tk.RIGHT)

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
        for word, cnt in sorted(self.app.wrong_notes.items(), key=lambda x: -x[1]):
            self.tree.insert("", tk.END, values=(word.term, word.meaning, f"{cnt}회"))
        self.status_var.set(f"총 {len(self.app.wrong_notes)}개 단어")
        self.app._update_wrong_badge()

    def _clear(self) -> None:
        self.app.wrong_notes.clear()
        self._refresh()


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.wrong_notes: dict[Word, int] = {}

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
        ttk.Button(buttons, text="단어장", command=self._open_wordbook).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(
            buttons, textvariable=self.badge_var, command=self._open_wrong_note
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def _open_wordbook(self) -> None:
        WordbookWindow(self.root, self)

    def _open_wrong_note(self) -> None:
        WrongNoteWindow(self.root, self)
        
    def _update_wrong_badge(self) -> None:
        self.badge_var.set(f"오답 노트 ({len(self.wrong_notes)})")

    def _record_wrong(self, word: Word) -> None:
        self.wrong_notes[word] = self.wrong_notes.get(word, 0) + 1
        self._update_wrong_badge()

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
            self._record_wrong(self.current)
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])