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
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # 모드 상태 변수 및 하단 모드 변경 버튼 UI 생성
        self.custom_mode = "ENG_TO_KOR"
        mode_frame = ttk.Frame(root)
        mode_frame.pack(pady=10)
        self.mode_label = ttk.Label(mode_frame, text="현재 모드: 영단어 보고 뜻 맞추기", foreground="blue")
        self.mode_label.pack(side=tk.LEFT, padx=6)
        ttk.Button(mode_frame, text="모드 변경", command=self.toggle_quiz_mode).pack(side=tk.LEFT, padx=6)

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

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

        # 한->영 모드일 경우 화면 표시 문제를 한국어 뜻으로 변경
        if hasattr(self, 'custom_mode') and self.custom_mode == "KOR_TO_ENG":
            self.word_var.set(self.current.meaning)

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        
        # 한->영 모드일 때는 한->영 전용 채점 로직으로 우회 처리
        if hasattr(self, 'custom_mode') and self.custom_mode == "KOR_TO_ENG":
            self.custom_check_kor_to_eng()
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
    def toggle_quiz_mode(self) -> None:
        """퀴즈 출제 방향(영->한 / 한->영)을 전환하고 새로운 문항을 출제합니다."""
        if self.custom_mode == "ENG_TO_KOR":
            self.custom_mode = "KOR_TO_ENG"
            self.mode_label.config(text="현재 모드: 뜻 보고 영단어 맞추기", foreground="green")
        else:
            self.custom_mode = "ENG_TO_KOR"
            self.mode_label.config(text="현재 모드: 영단어 보고 뜻 맞추기", foreground="blue")
        self.next_word()

    def custom_check_kor_to_eng(self) -> None:
        """제시된 한국어 뜻에 매칭되는 영어 단어 입력값을 검증하고 채점합니다."""
        if self.current is None:
            return
        self.checked = True
        self.total += 1
        
        # 입력값의 앞뒤 불필요한 공백을 제거하여 사용자의 오타를 최소화합니다.
        user_input = self.answer_entry.get().strip()
        
        # 대소문자 입력 구분을 방지하기 위해 모두 소문자로 변환 후 정답 여부를 판별합니다.
        if user_input.lower() == self.current.term.lower():
            self.score += 1
            self.feedback_var.set("정답입니다! Perfect!")
        else:
            self.feedback_var.set(f"오답입니다. 정답 영단어: {self.current.term}")
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])