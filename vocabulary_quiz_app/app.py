from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  # 1초 뒤 이펙트를 삭제하는 기능을 위해 root 참조를 저장합니다.
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.combo = 0  # 콤보수를 기록할 변수를 0으로 초기화합니다.

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.combo_var = tk.StringVar(value="combo:0")  # 콤보 문자열 변수를 생성합니다.

        # 우측 상단에 콤보수를 배치합니다 (anchor="e"로 오른쪽 정렬)
        ttk.Label(root, textvariable=self.combo_var, font=("NanumGothic", 11, "bold")).pack(anchor="e", padx=16, pady=(10, 0))

        ttk.Label(root, text="영단어").pack(pady=(5, 4))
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
            self.combo += 1  # 정답일 경우 콤보수를 1 증가시킵니다.
            self.feedback_var.set("정답입니다!")
            
            # 콤보수가 10이 되었을 때 화면 중앙에 perfect(?) 문구를 띄웁니다.
            if self.combo == 10:
                self.show_perfect_effect()
        else:
            self.combo = 0  # 오답일 경우 콤보수를 0으로 리셋합니다.
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            
        self.combo_var.set(f"combo:{self.combo}")  # 화면의 콤보 표시를 업데이트합니다.
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def show_perfect_effect(self) -> None:
        # 화면의 정중앙(relx=0.5, rely=0.5)에 perfect(?) 문구 라벨을 생성합니다.
        perfect_label = tk.Label(self.root, text="perfect(?)", font=("NanumGothic", 28, "bold"), fg="blue", bg="white", relief="solid", bd=1)
        perfect_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # 1000밀리초(1초) 후에 생성된 라벨을 파괴(삭제)합니다.
        self.root.after(1000, perfect_label.destroy)