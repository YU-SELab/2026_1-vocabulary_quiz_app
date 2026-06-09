from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.data import WORD_TOPICS
from vocabulary_quiz_app.quiz_logic import Word, check_answer, shuffle_words


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.topic_words = WORD_TOPICS
        self.rng = random.Random()
        self.quiz_words: list[Word] = []
        self.word_index = 0
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("460x360")
        root.resizable(False, False)

        self.selected_topic_var = tk.StringVar(value="전체 단어")
        self.word_var = tk.StringVar(value="학습 주제를 선택하세요.")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.topic_info_var = tk.StringVar(value="현재 학습 주제: 전체 단어")

        topic_frame = ttk.Frame(root)
        topic_frame.pack(pady=(16, 6))

        ttk.Label(topic_frame, text="학습 주제").pack(side=tk.LEFT, padx=(0, 8))

        self.topic_combo = ttk.Combobox(
            topic_frame,
            textvariable=self.selected_topic_var,
            values=list(self.topic_words.keys()),
            state="readonly",
            width=18,
        )
        self.topic_combo.pack(side=tk.LEFT)

        ttk.Button(
            topic_frame,
            text="주제 선택",
            command=self.start_topic_quiz,
        ).pack(side=tk.LEFT, padx=8)

        ttk.Label(root, textvariable=self.topic_info_var).pack(pady=(4, 8))

        ttk.Label(root, text="영단어").pack(pady=(8, 4))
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

        self.start_topic_quiz()

    def start_topic_quiz(self) -> None:
        topic = self.selected_topic_var.get()
        selected_words = self.topic_words.get(topic, self.words)

        self.quiz_words = shuffle_words(selected_words, self.rng)
        self.word_index = 0
        self.current = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.topic_info_var.set(f"현재 학습 주제: {topic}")
        self.score_var.set("Score: 0/0")
        self.feedback_var.set("선택한 주제의 단어를 무작위 순서로 출제합니다.")

        self.next_word()

    def next_word(self) -> None:
        if not self.quiz_words:
            self.feedback_var.set("출제할 단어가 없습니다.")
            return

        if self.word_index >= len(self.quiz_words):
            self.quiz_words = shuffle_words(self.quiz_words, self.rng)
            self.word_index = 0
            self.feedback_var.set("한 바퀴를 완료하여 단어 순서를 다시 섞었습니다.")
        else:
            self.feedback_var.set("")

        self.current = self.quiz_words[self.word_index]
        self.word_index += 1

        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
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
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")

        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])