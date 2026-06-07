from __future__ import annotations

import random
import tkinter as tk
from tkinter import messagebox, ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.is_add_mode = False  # 모드 상태

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340")  # 사이즈 변경
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        self.quiz_label1 = ttk.Label(root, text="영단어")
        self.quiz_label1.pack(pady=(16, 4))
        self.quiz_label2 = ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24))
        self.quiz_label2.pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        self.buttons_frame = ttk.Frame(root)
        self.buttons_frame.pack(pady=6)
        self.check_button = ttk.Button(self.buttons_frame, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        self.next_button = ttk.Button(self.buttons_frame, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        self.add_label_term = ttk.Label(root, text="추가할 영어 단어:")
        self.new_term_entry = ttk.Entry(root, font=("NanumGothic", 12))
        self.add_label_meaning = ttk.Label(root, text="추가할 한국어 뜻:")
        self.new_meaning_entry = ttk.Entry(root, font=("NanumGothic", 12))

        self.toggle_button = ttk.Button(root, text="단어 추가", command=self.toggle_mode)
        self.toggle_button.pack(pady=6)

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

    def toggle_mode(self) -> None:
        # 단어 추가 모드와 퀴즈 모드 전환
        if not self.is_add_mode:
            self.is_add_mode = True
            
            self.quiz_label1.pack_forget()
            self.quiz_label2.pack_forget()
            self.answer_entry.pack_forget()
            self.buttons_frame.pack_forget()

            self.toggle_button.pack_forget()
            self.add_label_term.pack(anchor=tk.W, padx=60)
            self.new_term_entry.pack(pady=(0, 12), fill=tk.X, padx=60)
            self.add_label_meaning.pack(anchor=tk.W, padx=60)
            self.new_meaning_entry.pack(pady=(0, 12), fill=tk.X, padx=60)
            self.toggle_button.pack(pady=6)

            self.toggle_button.configure(text="완료")
            self.new_term_entry.delete(0, tk.END)
            self.new_meaning_entry.delete(0, tk.END)
            self.new_term_entry.focus()
        else:
            term = self.new_term_entry.get().strip()
            meaning = self.new_meaning_entry.get().strip()

            if not term or not meaning:
                messagebox.showwarning("입력 오류", "두 칸이 모두 채워져야 완료할 수 있습니다.")
                return

            # 단어 추가
            self.words.append(Word(term=term, meaning=meaning))
            messagebox.showinfo("완료", f"'{term}' 단어가 추가되었습니다.")

            self.is_add_mode = False

            self.add_label_term.pack_forget()
            self.new_term_entry.pack_forget()
            self.add_label_meaning.pack_forget()
            self.new_meaning_entry.pack_forget()

            self.toggle_button.pack_forget()
            self.quiz_label1.pack(pady=(16, 4))
            self.quiz_label2.pack()
            self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
            self.buttons_frame.pack(pady=6)
            self.toggle_button.pack(pady=6)

            self.toggle_button.configure(text="단어 추가")
            self.next_word()
