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

        # ✨ [신규 기능 데이터 리스트] 틀린 단어들을 추적할 리스트와 현재 모드 상태 정의
        self.wrong_words: list[Word] = []
        self.is_wrong_answer_mode = False  # 일반 모드 / 오답 노트 모드 구분

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")  # UI 추가를 위해 세로 크기 조정
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="[일반 퀴즈 모드]")

        # ✨ [신규 기능 UI] 현재 어떤 모드인지 상단에 표시
        ttk.Label(root, textvariable=self.mode_var, foreground="blue", font=("NanumGothic", 10, "bold")).pack(pady=(10, 0))

        ttk.Label(root, text="영단어").pack(pady=(6, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        # ✨ [신규 기능 UI] 오답 노트 시작 버튼 (기본적으로 비활성화 상태)
        self.retry_button = ttk.Button(buttons, text="오답노트 풀기", command=self.start_wrong_answer_mode, state=["disabled"])
        self.retry_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        # ✨ [신규 기능 로직] 현재 진행 중인 모드에 맞춰 단어를 가져옴
        active_words = self.wrong_words if self.is_wrong_answer_mode else self.words

        if not active_words:
            if self.is_wrong_answer_mode:
                self.feedback_var.set("🎉 오답 노트를 모두 맞추셨습니다! 일반 모드로 돌아갑니다.")
                self.exit_wrong_answer_mode()
                return
            else:
                self.feedback_var.set("단어 목록이 비어 있습니다.")
                return

        self.current = draw_word(active_words, self.rng)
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
            self.feedback_var.set("정답입니다! 🎉")
            # ✨ [신규 기능 로직] 오답 노트 모드에서 맞췄다면 해당 단어를 오답 노트에서 제거
            if self.is_wrong_answer_mode and self.current in self.wrong_words:
                self.wrong_words.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            # ✨ [신규 기능 로직] 일반 모드에서 틀렸을 경우 오답 리스트에 추가 (중복 방지)
            if not self.is_wrong_answer_mode and self.current not in self.wrong_words:
                self.wrong_words.append(self.current)

        # ✨ [신규 기능 UI 갱신] 틀린 단어가 생기면 오답 노트 버튼 활성화
        if self.wrong_words and not self.is_wrong_answer_mode:
            self.retry_button.state(["!disabled"])
            self.retry_button.configure(text=f"오답노트 ({len(self.wrong_words)})")
        elif not self.wrong_words:
            self.retry_button.state(["disabled"])
            self.retry_button.configure(text="오답노트 풀기")

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    # ✨ [신규 기능 함수] 오답 노트 모드 진입
    def start_wrong_answer_mode(self) -> None:
        if not self.wrong_words:
            return
        self.is_wrong_answer_mode = True
        self.mode_var.set("[🚨 오답 노트 재도전 모드]")
        self.retry_button.state(["disabled"])
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.next_word()

    # ✨ [신규 기능 함수] 오답 노트 종료 및 일반 모드 복귀
    def exit_wrong_answer_mode(self) -> None:
        self.is_wrong_answer_mode = False
        self.mode_var.set("[일반 퀴즈 모드]")
        if self.wrong_words:
            self.retry_button.state(["!disabled"])
            self.retry_button.configure(text=f"오답노트 ({len(self.wrong_words)})")
        else:
            self.retry_button.state(["disabled"])
            self.retry_button.configure(text="오답노트 풀기")
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.next_word()
