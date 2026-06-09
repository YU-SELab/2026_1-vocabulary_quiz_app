from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

class MainPage(tk.Frame):

    def __init__(self, parent, app: VocabularyQuizApp) -> None:
        super().__init__(parent)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        self.tip_var = tk.StringVar(value="Enter: 채점하기, shift Enter: 힌트보기")

        ttk.Label(self, text="영단어").pack(pady=(16, 4))
        ttk.Label(self, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(self, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        self.answer_entry.bind("<Return>", lambda event: app.onEnterKeyPressed(self))
        self.answer_entry.bind("<Shift-Return>", lambda event: app.get_hint(self))

        buttons = ttk.Frame(self)
        buttons.pack(pady=6)

        self.hint_button = ttk.Button(buttons, text="힌트", command=lambda : app.get_hint(self))
        self.hint_button.pack(side=tk.LEFT, padx=6)

        self.check_button = ttk.Button(buttons, text="채점", command=lambda : app.check_current(self))
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(buttons, text="다음", command=lambda: app.next_word(self)).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(self, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(self, textvariable=self.score_var).pack()

        ttk.Label(self, textvariable=self.tip_var, font=("NanumGothic", 10)).pack()


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.hint_showed = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        container = tk.Frame(root)
        container.pack(fill="both", expand=True)

        self.frames = {}
        for page in (MainPage, ):
            frame = page(container, self)
            self.frames[page] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(MainPage)

        self.next_word(self.frames[MainPage])

    def show_frame(self, page):
        self.frames[page].tkraise()
    
    def next_word(self, frame: MainPage) -> None:

        self.current = draw_word(self.words, self.rng)

        self.checked = False
        self.hint_showed = False

        frame.word_var.set(self.current.term)
        frame.tip_var.set("Enter: 채점하기, shift Enter: 힌트보기")
        frame.answer_entry.delete(0, tk.END)
        frame.feedback_var.set("")

        frame.check_button.state(["!disabled"])
        frame.hint_button.state(["!disabled"])
        frame.answer_entry.focus()

    def check_current(self, frame: MainPage) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = frame.answer_entry.get()
        if check_answer(self.current, user_input):
            a = 0.5 if self.hint_showed else 1
            self.score += a
            frame.feedback_var.set(f"정답입니다! 점수 +{a}점!")
        else:
            frame.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        frame.score_var.set(f"Score: {self.score}/{self.total}")
        frame.check_button.state(["disabled"])
        frame.hint_button.state(["disabled"])

        frame.tip_var.set("Enter: 다음 문제")

    def onEnterKeyPressed(self, frame: MainPage) -> None:
        if self.current is None:
            return
        
        if self.checked:
            self.next_word(frame)
        else:
            self.check_current(frame)

    def get_hint(self, frame: MainPage) -> None:
        if self.current is None or self.checked or self.hint_showed:
            return
        
        self.hint_showed = True
        
        frame.feedback_var.set(f"힌트: {self.current.hint}")
        frame.hint_button.state(["disabled"])

        frame.tip_var.set("Enter: 채점하기")