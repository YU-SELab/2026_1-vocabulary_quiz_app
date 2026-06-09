from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, filedialog, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
from vocabulary_quiz_app.wordlist_io import WordlistError, load_words, save_words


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
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        io_buttons = ttk.Frame(root)
        io_buttons.pack(pady=(10, 0))
        ttk.Button(
            io_buttons, text="단어장 불러오기", command=self.import_wordlist
        ).pack(side=tk.LEFT, padx=6)
        ttk.Button(
            io_buttons, text="단어장 내보내기", command=self.export_wordlist
        ).pack(side=tk.LEFT, padx=6)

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

    def import_wordlist(self) -> None:
        path = filedialog.askopenfilename(
            title="단어장 불러오기",
            filetypes=[("단어장 파일", "*.csv *.json"), ("모든 파일", "*.*")],
        )
        if not path:
            return
        try:
            words = load_words(path)
        except WordlistError as exc:
            messagebox.showerror("불러오기 실패", str(exc))
            return
        self.words = words
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.next_word()
        messagebox.showinfo("불러오기 완료", f"{len(words)}개의 단어를 불러왔습니다.")

    def export_wordlist(self) -> None:
        path = filedialog.asksaveasfilename(
            title="단어장 내보내기",
            defaultextension=".csv",
            filetypes=[("CSV 파일", "*.csv"), ("JSON 파일", "*.json")],
        )
        if not path:
            return
        try:
            save_words(self.words, path)
        except WordlistError as exc:
            messagebox.showerror("내보내기 실패", str(exc))
            return
        messagebox.showinfo("내보내기 완료", f"{len(self.words)}개의 단어를 저장했습니다.")
