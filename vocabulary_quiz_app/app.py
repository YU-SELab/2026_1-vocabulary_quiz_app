from __future__ import annotations #Tkinter GUI 앱

import random
import tkinter as tk
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.all_words = words       # 전체 단어 원본 저장
        self.words = words           # 현재 선택된 난이도의 단어 목록
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")     # UI 공간 확보를 위해 세로 높이 수정
        root.resizable(False, False)

        # --- 난이도 UI 세션 ---
        diff_frame = ttk.Frame(root)
        diff_frame.pack(pady=(12, 4))
        
        ttk.Label(diff_frame, text="난이도:").pack(side=tk.LEFT, padx=5)
        self.diff_var = tk.StringVar(value="전체")
        self.diff_combo = ttk.Combobox(
            diff_frame, 
            textvariable=self.diff_var, 
            values=["전체", "초급", "중급", "고급"], 
            state="readonly", 
            width=8
        )
        self.diff_combo.pack(side=tk.LEFT, padx=5)
        self.diff_combo.bind("<<ComboboxSelected>>", self.on_difficulty_change)
        # ----------------------

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(10, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        
        # 채점 버튼 변수 정의
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        # [중요] 다음 버튼 변수 정의 (이 부분이 self.next_button으로 선언되어 있어야 에러가 안 납니다)
        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        # 모든 UI(버튼 포함)가 생성된 뒤 맨 마지막에 호출해야 합니다.
        self.next_word()

    def on_difficulty_change(self, event=None) -> None:
        """난이도가 변경되었을 때 단어 목록을 필터링하고 점수를 초기화합니다."""
        selected = self.diff_var.get()
        
        if selected == "전체":
            self.words = self.all_words
        else:
            self.words = [w for w in self.all_words if w.difficulty == selected]
        
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.next_word()

    def next_word(self) -> None:
        # 해당 난이도에 단어가 하나도 없을 때 버튼 비활성화 예외 처리
        if not self.words:
            self.word_var.set("단어가 없습니다!")
            self.check_button.state(["disabled"])
            self.next_button.state(["disabled"])
            return
            
        self.check_button.state(["!disabled"])
        self.next_button.state(["!disabled"])
        
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.check_button.state(["disabled"])

        user_input = self.answer_entry.get()
        is_correct = check_answer(self.current, user_input)

        self.total += 1
        if is_correct:
            self.score += 1
            self.feedback_var.set("✨ 정답입니다! ✨")
        else:
            self.feedback_var.set(f"❌ 오답입니다! (정답: {self.current.meaning})")

        self.score_var.set(f"Score: {self.score}/{self.total}")