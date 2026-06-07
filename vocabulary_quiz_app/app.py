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
        root.geometry("450x300")  # 힌트 라벨이 들어갈 수 있도록 창 크기를 약간 키웠습니다.
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.hint_var = tk.StringVar(value="")  # ✨ 힌트 텍스트를 담을 변수 추가
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        # --- 버튼 프레임 구간 ---
        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        # ✨ 힌트 버튼 추가 (클릭 시 self.show_hint 함수 실행)
        self.hint_button = ttk.Button(buttons, text="힌트", command=self.show_hint)
        self.hint_button.pack(side=tk.LEFT, padx=6)
        
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )
        # ------------------------

        ttk.Label(root, textvariable=self.hint_var, foreground="blue").pack(pady=2) # ✨ 힌트 표시 라벨 추가
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.hint_var.set("")  # ✨ 다음 단어로 넘어갈 때 힌트 초기화
        self.checked = False
        self.check_button.state(["!disabled"])
        self.hint_button.state(["!disabled"])  # ✨ 힌트 버튼 활성화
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
        self.hint_button.state(["disabled"])  # ✨ 채점 후에는 힌트 버튼 비활성화

    # ✨ 신규 추가된 힌트 기능 함수
    def show_hint(self) -> None:
        if self.current is None or self.checked:
            return
        
        meaning = self.current.meaning.strip()
        if meaning:
            # 글자 수 정보와 함께 첫 글자를 힌트로 제공 (예: "사..." (3글자))
            hint_text = f"힌트: {meaning[0]}... ({len(meaning)}글자)"
            self.hint_var.set(hint_text)
            self.hint_button.state(["disabled"])  # 힌트는 한 문제당 한 번만 누르도록 비활성화