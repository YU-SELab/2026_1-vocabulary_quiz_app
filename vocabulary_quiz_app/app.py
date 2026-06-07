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

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  # ✨ after 함수 사용을 위해 root를 인스턴스 변수로 저장
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        
        # ✨ 타이머 관련 변수 추가
        self.time_left = 15  # 제한 시간 15초
        self.timer_id: str | None = None  # 타이머 이벤트를 추적하고 취소하기 위한 ID

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("450x320")  # 타이머 라벨을 위해 세로 크기를 살짝 더 키웠습니다.
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.timer_var = tk.StringVar(value="남은 시간: 15초")  # ✨ 타이머 텍스트 변수
        self.hint_var = tk.StringVar(value="")  # (첫 번째 PR 기능 유지)
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # ✨ 상단에 타이머 라벨 배치 (붉은색 글씨로 강조)
        ttk.Label(root, textvariable=self.timer_var, font=("NanumGothic", 12, "bold"), foreground="red").pack(pady=(10, 0))

        ttk.Label(root, text="영단어").pack(pady=(6, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        self.hint_button = ttk.Button(buttons, text="힌트", command=self.show_hint)
        self.hint_button.pack(side=tk.LEFT, padx=6)
        
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.hint_var, foreground="blue").pack(pady=2)
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        # ✨ 새로운 문제로 넘어갈 때 기존 타임아웃 스케줄이 있다면 취소
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.hint_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.hint_button.state(["!disabled"])
        self.answer_entry.focus()
        
        # ✨ 타이머 초기화 및 카운트다운 시작
        self.time_left = 15
        self.timer_var.set(f"남은 시간: {self.time_left}초")
        self.update_timer()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
            
        # ✨ 사용자가 채점 버튼을 누르면 카운트다운을 멈춤
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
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
        self.hint_button.state(["disabled"])

    def show_hint(self) -> None:
        if self.current is None or self.checked:
            return
        meaning = self.current.meaning.strip()
        if meaning:
            hint_text = f"힌트: {meaning[0]}... ({len(meaning)}글자)"
            self.hint_var.set(hint_text)
            self.hint_button.state(["disabled"])

    # ✨ 신규 추가된 타이머 카운트다운 함수
    def update_timer(self) -> None:
        if self.checked:  # 이미 채점되었거나 정답을 맞췄다면 타이머를 구동하지 않음
            return
            
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(f"남은 시간: {self.time_left}초")
            # 1000밀리초(1초) 후에 자기 자신(update_timer)을 다시 호출
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            # ✨ 시간이 0초가 되었을 때의 타임아웃 처리 로직
            self.checked = True
            self.total += 1
            self.feedback_var.set(f"시간 초과! 정답은 '{self.current.meaning}'입니다.")
            self.score_var.set(f"Score: {self.score}/{self.total}")
            self.check_button.state(["disabled"])
            self.hint_button.state(["disabled"])