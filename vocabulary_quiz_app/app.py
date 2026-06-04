from __future__ import annotations

import random
import tkinter as tk
# [변경사항] 알림창을 띄우기 위해 messagebox를 추가했습니다.
from tkinter import ttk, font, messagebox 

# [변경사항] 순서대로 출제하므로 draw_word는 제외하고 가져옵니다.
from vocabulary_quiz_app.quiz_logic import Word, check_answer


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.all_words = words  # 전체 단어 원본 보관
        self.rng = random.Random()
        
        # [추가] 현재 라운드에서 풀 단어들 (복사 후 무작위로 섞기)
        self.current_pool = list(words)
        self.rng.shuffle(self.current_pool)
        self.pool_index = 0     # 현재 몇 번째 단어를 풀고 있는지 가리키는 인덱스
        
        # [추가] 틀린 단어들을 모아둘 오답 노트 리스트
        self.incorrect_words: list[Word] = []
        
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

        self.feedback_label = ttk.Label(root, textvariable=self.feedback_var)
        self.feedback_label.pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        root.bind('<Return>', self.handle_enter)

        self.next_word()

    def handle_enter(self, event) -> None:
        if not self.checked:
            self.check_current()
        else:
            self.next_word()

    def next_word(self) -> None:
        # [변경사항] 현재 문제 풀 안에 있는 단어를 다 풀었는지 검사합니다.
        if self.pool_index >= len(self.current_pool):
            self.show_round_summary()
            return

        # 섞여 있는 단어 목록에서 순서대로 하나씩 꺼냅니다.
        self.current = self.current_pool[self.pool_index]
        self.pool_index += 1  # 다음 문제를 위해 인덱스 증가
        
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.feedback_label.configure(foreground="black")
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
            self.feedback_label.configure(foreground="blue")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            self.feedback_label.configure(foreground="red")
            # [추가] 틀린 문제를 오답 노트 리스트에 저장합니다.
            self.incorrect_words.append(self.current)
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    # [추가] 한 라운드가 끝났을 때 오답 노트를 제안하는 함수
    def show_round_summary(self) -> None:
        if self.incorrect_words:
            # 틀린 문제가 있다면 오답 노트를 풀 건지 물어봅니다.
            msg = f"라운드가 끝났습니다!\n현재 점수: {self.score}/{self.total}\n\n틀린 단어 {len(self.incorrect_words)}개를 오답 노트로 다시 푸시겠습니까?"
            response = messagebox.askyesno("라운드 종료", msg)
            
            if response:  # '예'를 누른 경우
                # 오답들만 모아서 새로운 출제 풀을 구성합니다.
                self.current_pool = list(self.incorrect_words)
                self.rng.shuffle(self.current_pool)
                self.incorrect_words = []  # 다음 오답을 위해 비우기
                self.pool_index = 0
                self.next_word()
            else:  # '아니오'를 누른 경우 전체 초기화 후 처음부터 시작
                self.reset_full_quiz()
        else:
            # 다 맞춘 경우 축하 메시지를 띄웁니다.
            messagebox.showinfo("축하합니다!", f"대단합니다! 모든 단어를 맞췄습니다! ({self.score}/{self.total})\n처음부터 다시 시작합니다.")
            self.reset_full_quiz()

    # [추가] 게임을 완전히 처음부터 새로 시작하는 함수
    def reset_full_quiz(self) -> None:
        self.current_pool = list(self.all_words)
        self.rng.shuffle(self.current_pool)
        self.incorrect_words = []
        self.pool_index = 0
        self.score = 0
        self.total = 0
        self.next_word()