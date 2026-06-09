from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

# ✨ [수정] quiz_logic에서 신규 추가한 get_word_hint 함수도 함께 불러옵니다.
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, get_word_hint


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
        # ✨ [수정] 힌트 메시지가 길어질 수 있으므로 창 너비를 420 -> 500으로 살짝 넓혀 버그를 방지합니다.
        root.geometry("500x280")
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
        
        # ✨ [신규 기능 추가] 화면에 '힌트' 버튼을 배치합니다.
        self.hint_button = ttk.Button(buttons, text="힌트", command=self.show_hint)
        self.hint_button.pack(side=tk.LEFT, padx=6)
        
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
        # ✨ [신규 기능 추가] 다음 단어로 넘어가면 힌트 버튼도 다시 활성화합니다.
        self.hint_button.state(["!disabled"])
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
        # ✨ [신규 기능 추가] 채점이 끝나면 힌트 버튼도 비활성화합니다.
        self.hint_button.state(["disabled"])

    # ✨ [신규 기능 추가] 힌트 버튼을 눌렀을 때 실행될 로직 함수
    def show_hint(self) -> None:
        if self.current is None or self.checked:
            return
        # quiz_logic에 구현해 둔 힌트 생성 함수를 호출하여 화면에 띄웁니다.
        hint_msg = get_word_hint(self.current)
        self.feedback_var.set(hint_msg)
        # 힌트는 문제당 딱 한 번만 볼 수 있도록 버튼을 비활성화합니다.
        self.hint_button.state(["disabled"])