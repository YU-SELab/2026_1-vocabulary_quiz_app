from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

# [업데이트] quiz_logic에서 신규 추가한 OX 함수들도 함께 임포트합니다.
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, generate_ox_question, check_ox_answer


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # [신규 추가] OX 모드 상태 관리를 위한 변수
        self.is_ox_mode = False
        self.current_ox_relation = True

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        # 모드 선택 버튼이 들어가므로 세로 길이를 살짝 늘려줍니다 (280 -> 330)
        root.geometry("420x330")
        root.resizable(False, False)

        # ✨ [신규 추가] 상단 모드 전환 탭 (주관식 <-> OX)
        mode_frame = ttk.Frame(root)
        mode_frame.pack(pady=(12, 0))
        ttk.Button(mode_frame, text="주관식 모드", command=self.switch_to_normal).pack(side=tk.LEFT, padx=6)
        ttk.Button(mode_frame, text="OX 스피드 모드", command=self.switch_to_ox).pack(side=tk.LEFT, padx=6)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 22)).pack()

        # 1️ 기존 주관식 전용 UI 영역 (레이아웃 그룹화)
        self.normal_ui_frame = ttk.Frame(root)
        self.normal_ui_frame.pack(pady=6)

        self.answer_entry = ttk.Entry(self.normal_ui_frame, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=6, ipadx=6, ipady=4)

        buttons = ttk.Frame(self.normal_ui_frame)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)

        # 2️ [신규 추가] OX 모드 전용 UI 영역 (기본 상태는 숨김)
        self.ox_ui_frame = ttk.Frame(root)
        
        self.btn_o = ttk.Button(self.ox_ui_frame, text="O (일치)", command=lambda: self.check_ox(True))
        self.btn_o.pack(side=tk.LEFT, padx=12, ipadx=10, ipady=4)
        
        self.btn_x = ttk.Button(self.ox_ui_frame, text="X (불일치)", command=lambda: self.check_ox(False))
        self.btn_x.pack(side=tk.LEFT, padx=12, ipadx=10, ipady=4)

        # 3️ 하단 공통 기능 영역 (다음 버튼 및 스코어 세팅)
        bottom_frame = ttk.Frame(root)
        bottom_frame.pack(pady=6)
        ttk.Button(bottom_frame, text="다음 단어 ➡️", command=self.next_word).pack()

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=6)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    # [신규 추가] 주관식 모드로 화면 변경
    def switch_to_normal(self) -> None:
        self.is_ox_mode = False
        self.ox_ui_frame.pack_forget()  # OX 버튼 숨기기
        self.normal_ui_frame.pack(pady=6)  # 주관식 UI 보이기
        self.next_word()

    # [신규 추가] OX 모드로 화면 변경
    def switch_to_ox(self) -> None:
        self.is_ox_mode = True
        self.normal_ui_frame.pack_forget()  # 주관식 UI 숨기기
        self.ox_ui_frame.pack(pady=25)  # OX 버튼 보이기
        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.feedback_var.set("")
        self.checked = False
        
        if not self.is_ox_mode:
            # 기본 주관식 로직
            self.word_var.set(self.current.term)
            self.answer_entry.delete(0, tk.END)
            self.check_button.state(["!disabled"])
            self.answer_entry.focus()
        else:
            # [신규 연동] OX 모드 질문 생성 알고리즘 가동
            display_meaning, correct_relation = generate_ox_question(self.current, self.words, self.rng)
            self.current_ox_relation = correct_relation
            # 화면 레이블에 단어와 무작위 매칭된 뜻을 한눈에 표시
            self.word_var.set(f"{self.current.term} ➡️ {display_meaning}")
            self.btn_o.state(["!disabled"])
            self.btn_x.state(["!disabled"])

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다! 🎉")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    # [신규 추가] OX 모드 전용 채점 및 피드백 처리 함수
    def check_ox(self, user_choice: bool) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        
        # quiz_logic의 검증 기능과 매핑
        if check_ox_answer(user_choice, self.current_ox_relation):
            self.score += 1
            self.feedback_var.set("정답입니다! ⭕")
        else:
            self.feedback_var.set(f"틀렸습니다! ❌  정답: {self.current.meaning}")
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.btn_o.state(["disabled"])
        self.btn_x.state(["disabled"])
