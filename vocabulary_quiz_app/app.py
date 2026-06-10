from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, WrongAnswerNote, check_answer, draw_word



class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.wrong_note = WrongAnswerNote()
        self.is_wrong_note_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)

        self.mode_var = tk.StringVar(value="일반 모드")
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, textvariable=self.mode_var, font=("NanumGothic", 10, "bold")).pack(pady=(12, 4))

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        mode_buttons = ttk.Frame(root)
        mode_buttons.pack(pady=6)
        self.wrong_note_button = ttk.Button(mode_buttons, text="오답 노트 (0)", command=self.enter_wrong_note_mode)
        self.wrong_note_button.pack(side=tk.LEFT, padx=6)
        self.normal_mode_button = ttk.Button(mode_buttons, text="일반 모드로", command=self.enter_normal_mode, state="disabled")
        self.normal_mode_button.pack(side=tk.LEFT, padx=6)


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
        if self.is_wrong_note_mode:
            if self.wrong_note.is_empty():
                self.feedback_var.set("오답 노트를 모두 완료했습니다!")
                self.is_wrong_note_mode = False
                self.update_mode_ui()
                word_list = self.words
            else:
                word_list = self.wrong_note.get_words()
        else:
            word_list = self.words

        self.current = draw_word(word_list, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        if not (self.is_wrong_note_mode and self.wrong_note.is_empty()):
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
            if self.is_wrong_note_mode:
                self.wrong_note.remove(self.current)
                self.update_mode_ui()
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            if not self.is_wrong_note_mode:
                self.wrong_note.add(self.current)
                self.update_mode_ui()

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
    def update_mode_ui(self) -> None:
        if self.is_wrong_note_mode:
            self.mode_var.set(f"오답 노트 모드 (남은 단어: {len(self.wrong_note.get_words())})")
            self.wrong_note_button.state(["disabled"])
            self.normal_mode_button.state(["!disabled"])
        else:
            self.mode_var.set("일반 모드")
            wrong_count = len(self.wrong_note.get_words())
            self.wrong_note_button.configure(text=f"오답 노트 ({wrong_count})")
            if wrong_count > 0:
                self.wrong_note_button.state(["!disabled"])
            else:
                self.wrong_note_button.state(["disabled"])
            self.normal_mode_button.state(["disabled"])

    def enter_wrong_note_mode(self) -> None:
        if self.wrong_note.is_empty():
            return
        self.is_wrong_note_mode = True
        self.update_mode_ui()
        self.next_word()

    def enter_normal_mode(self) -> None:
        self.is_wrong_note_mode = False
        self.update_mode_ui()
        self.next_word()