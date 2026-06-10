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
        self.wrong_words: list[Word] = [] #오답 누적 리스트
        self.review_mode: bool = False #복습 모드 여부

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340") #버튼 추가했기 때문에 높이 증가
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value = "전체 문제") #현재 모드 표시

        ttk.Label(root, textvariable=self.mode_var).pack(pady=(10,0)) 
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

        #모드 전환 버튼 2개
        mode_buttons = ttk.Frame(root)
        mode_buttons.pack(pady=4)
        ttk.Button(mode_buttons, text = "오답 복습", command=self.start_review).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(mode_buttons, text="전체 문제", command=self.start_normal).pack(
             side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        #복습 모드에서 오답이 모두 소진된 경우 자동 복귀
        completed_review = False
        if self.review_mode and not self.wrong_words:
            self.review_mode = False
            self._update_mode_label()
            completed_review = True

        pool = self.wrong_words if self.review_mode else self.words  
        self.current = draw_word(pool, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set(
            "모든 오답을 맞혔습니다! 전체 문제로 돌아갑니다." if completed_review else ""
        )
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
            #복습 모드에서 정답이면 오답 목록에서 제거
            if self.review_mode and self.current in self.wrong_words:
                self.wrong_words.remove(self.current)
                self._update_mode_label()
        else:
            #오답이면 목록에 추가 (중복 방지)
            if self.current not in self.wrong_words:
                self.wrong_words.append(self.current)
                self._update_mode_label()
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    #오답 복습 모드 시작
    def start_review(self) -> None:
        if not self.wrong_words:
            self.feedback_var.set("아직 오답이 없습니다!")
            return
        self.review_mode = True
        self._update_mode_label()
        self.next_word()

    #전체 문제 모드로 복귀
    def start_normal(self) -> None:
        self.review_mode = False
        self._update_mode_label()
        self.next_word()

    #상단 모드 라벨 갱신
    def _update_mode_label(self) -> None:
        if self.review_mode:
            self.mode_var.set(f"오답 복습 중 ({len(self.wrong_words)}개)")
        elif self.wrong_words:
            self.mode_var.set(f"전체 문제 (오답 {len(self.wrong_words)}개 누적)")
        else:
            self.mode_var.set("전체 문제")