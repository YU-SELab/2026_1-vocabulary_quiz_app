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

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x330")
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
        ttk.Button(root, text="새 단어 추가", command=self.open_add_word_window).pack(pady=10)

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

    def open_add_word_window(self) -> None:
        add_win = tk.Toplevel()
        add_win.title("새 단어 추가")
        add_win.geometry("260x180")
        add_win.resizable(False, False)
        add_win.grab_set()

        ttk.Label(add_win, text="영단어:").pack(pady=(12, 2))
        term_entry = ttk.Entry(add_win)
        term_entry.pack()
        term_entry.focus()

        ttk.Label(add_win, text="뜻 (한국어):").pack(pady=(10, 2))
        meaning_entry = ttk.Entry(add_win)
        meaning_entry.pack()

        def save_word() -> None:
            term = term_entry.get().strip()
            meaning = meaning_entry.get().strip()
            
            if term and meaning:
                new_word = Word(term=term, meaning=meaning)
                self.words.append(new_word)

                import os
                
                current_dir = os.path.dirname(__file__)
                data_file_path = os.path.join(current_dir, "data.py")
                
                py_code = "from __future__ import annotations\n\n"
                py_code += "from vocabulary_quiz_app.quiz_logic import Word\n\n"
                py_code += "WORDS: list[Word] = [\n"
                
                for w in self.words:
                    py_code += f'    Word(term="{w.term}", meaning="{w.meaning}"),\n'
                py_code += "]\n"
                
                with open(data_file_path, "w", encoding="utf-8") as f:
                    f.write(py_code)
                
                self.current = new_word
                self.word_var.set(self.current.term)
                self.answer_entry.delete(0, tk.END)
                self.feedback_var.set("새 단어가 저장되었습니다!")
                self.checked = False
                self.check_button.state(["!disabled"])
                self.answer_entry.focus()

                add_win.destroy()  

        ttk.Button(add_win, text="저장", command=save_word).pack(pady=16)