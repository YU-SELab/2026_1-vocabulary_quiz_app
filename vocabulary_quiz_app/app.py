from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # 오답 단어 리스트
        self.wrong_words: list[Word] = []
        # 복습 모드 여부
        self.review_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x300")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="")

        ttk.Label(root, textvariable=self.mode_var, font=("NanumGothic", 10)).pack(pady=(10, 0))
        ttk.Label(root, text="영단어").pack(pady=(4, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.review_button = ttk.Button(buttons, text="오답 복습", command=self.start_review)
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        pool = self.wrong_words if self.review_mode else self.words

        # 복습 모드에서 오답 리스트가 비면 복습 완료로 처리
        if self.review_mode and not self.wrong_words:
            messagebox.showinfo("복습 완료", "오답 단어를 모두 맞혔습니다!")
            self.stop_review()
            return

        self.current = draw_word(pool, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        # 채점하고, 오답 리스트를 업데이트한다.

        if self.current is None or self.checked:
            return

        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()

        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            # 복습 모드에서 맞히면 오답 리스트에서 제거함
            if self.review_mode and self.current in self.wrong_words:
                self.wrong_words.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            # 복습 모드에서 틀려도 유지(중복 방지)
            if not self.review_mode and self.current not in self.wrong_words:
                self.wrong_words.append(self.current)

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self._update_review_button()
        self.check_button.state(["disabled"])

    def start_review(self) -> None:
        # 오답 복습 구현

        if not self.wrong_words:
            messagebox.showinfo("오답 없음", "아직 틀린 단어가 없습니다!")
            return
        self.review_mode = True
        self.mode_var.set(f"🔁 오답 복습 모드  |  남은 단어: {len(self.wrong_words)}개")
        self.review_button.config(text="복습 종료", command=self.stop_review)
        self.next_word()

    def stop_review(self) -> None:
        # 오답 복습 모드 종료, 일반 모드로 전환

        self.review_mode = False
        self.mode_var.set("")
        self.review_button.config(text="오답 복습", command=self.start_review)
        self._update_review_button()
        self.next_word()

    def _update_review_button(self) -> None:
        # 채점 후 버튼 텍스트와 모드 갱신
        count = len(self.wrong_words)
        if self.review_mode:
            self.mode_var.set(f"🔁 오답 복습 모드  |  남은 단어: {count}개")
        else:
            label = f"오답 복습 ({count})" if count > 0 else "오답 복습"
            self.review_button.config(text=label)