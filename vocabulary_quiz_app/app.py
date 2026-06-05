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
        self.score = 0.0
        self.total = 0
        self.hint_revealed: list[int] = []  # 공개된 글자 인덱스 목록
 
        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)
 
        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)
 
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.hint_var = tk.StringVar(value="")
        self.hint_info_var = tk.StringVar(value="")
 
        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()
 
        ttk.Label(root, textvariable=self.hint_var, foreground="steelblue").pack(pady=(4, 0))
        ttk.Label(root, textvariable=self.hint_info_var, foreground="gray").pack()
 
        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=10, ipadx=6, ipady=4)
 
        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.hint_button = ttk.Button(buttons, text="힌트 (-0.5점)", command=self.show_next_hint)
        self.hint_button.pack(side=tk.LEFT, padx=6)
 
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()
 
        self.next_word()
 
    def _build_hint_display(self) -> str:
        """공개된 인덱스의 글자만 보여주고 나머지는 _ 로 표시한다."""
        if self.current is None:
            return ""
        return " ".join(
            ch if i in self.hint_revealed else "_"
            for i, ch in enumerate(self.current.meaning)
        )
 
    def show_next_hint(self) -> None:
        """힌트 버튼을 누를 때마다 뜻의 무작위 위치 글자를 하나씩 공개한다.
        
        힌트를 사용할 때마다 0.5점이 감점되며,
        마지막 한 글자만 남으면 힌트 버튼이 비활성화된다.
        """
        if self.current is None or self.checked:
            return
 
        meaning = self.current.meaning
        hidden_indices = [i for i in range(len(meaning)) if i not in self.hint_revealed]
 
        # 마지막 한 글자는 남겨두고 힌트 제공 중단
        if len(hidden_indices) <= 1:
            self.hint_button.state(["disabled"])
            return
 
        # 숨겨진 글자 중 무작위로 하나 선택해 공개
        chosen = self.rng.choice(hidden_indices)
        self.hint_revealed.append(chosen)
        self.score = max(0.0, self.score - 0.5)
 
        self.hint_var.set(f"힌트: {self._build_hint_display()}")
        self.hint_info_var.set(f"힌트 {len(self.hint_revealed)}회 사용 | 총 {len(meaning)}글자")
        self.score_var.set(f"Score: {self.score:.1f}/{self.total}")
 
        # 다음 누르면 마지막 한 글자만 남으므로 버튼 비활성화
        remaining = [i for i in range(len(meaning)) if i not in self.hint_revealed]
        if len(remaining) <= 1:
            self.hint_button.state(["disabled"])
 
    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.hint_var.set("")
        self.hint_info_var.set("")
        self.checked = False
        self.hint_revealed = []
        self.check_button.state(["!disabled"])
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
        self.score_var.set(f"Score: {self.score:.1f}/{self.total}")
        self.check_button.state(["disabled"])
        self.hint_button.state(["disabled"])
 