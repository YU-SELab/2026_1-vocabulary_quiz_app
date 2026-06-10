from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word, get_choices


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # 0610_데이터 추가_sj
        self.mc_mode = False  # 모드 상태
        self.current_choices: list[str] = []  # 현재 보기 목록

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x310") # 0610_윈도우 창 크기 변경_sj
        #root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # 0610_모드 전환 버튼 추가_sj
        self.mode_button = ttk.Button(root, text="객관식 모드로 전환", command=self.toggle_mode)
        self.mode_button.pack(pady=(8, 0))

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        # 0610_객관식 버튼 4개 추가_sj
        self.mc_frame = ttk.Frame(root)
        self.choice_buttons: list[ttk.Button] = []
        for i in range(4):
            btn = ttk.Button(self.mc_frame, text="", width=16,
                            command=lambda i=i: self.check_choice(i))
            btn.grid(row=i // 2, column=i % 2, padx=4, pady=3)  # 2x2 배치            
            self.choice_buttons.append(btn) 

        # 주관식
        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)


        self.buttons_frame = ttk.Frame(root)
        self.buttons_frame.pack(pady=6)
        self.check_button = ttk.Button(self.buttons_frame, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)

        self.next_button = ttk.Button(self.buttons_frame, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    # 0610_주관식 <-> 객관식 토글 전환_sj
    def toggle_mode(self) -> None:
        self.mc_mode = not self.mc_mode
        if self.mc_mode:
            self.mode_button.config(text="주관식 모드로 전환")
            self.answer_entry.pack_forget()   # 입력칸 숨김 처리
            self.check_button.pack_forget()   # 채점버튼 숨김 처리
            self.mc_frame.pack(pady=8, before=self.buttons_frame)
 
        else:
            self.mode_button.config(text="객관식 모드로 전환")
            self.mc_frame.pack_forget() #frame 숨김 처리
            self.answer_entry.pack(pady=12, ipadx=6, ipady=4, before=self.buttons_frame)
            self.check_button.pack(side=tk.LEFT, padx=6, before=self.next_button)  # 다음 버튼 앞에
        self.feedback_var.set("")
        self.next_word()


    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.feedback_var.set("")
        self.checked = False

        # 0610_객관식: 보기 생성 후 버튼에 텍스트 설정_sj
        if self.mc_mode:
            self.current_choices = get_choices(self.current, self.words, self.rng)
            for i, btn in enumerate(self.choice_buttons):
                btn.config(text=self.current_choices[i], state="normal")

        else:
            self.answer_entry.delete(0, tk.END)
            self.check_button.state(["!disabled"])
            self.answer_entry.focus()


    def check_current(self) -> None:
        if self.current is None or self.checked:
            return

        user_input = self.answer_entry.get().strip()  # 0610_공백 제거 처리_sj

        # 0610_빈칸 입력 예외 처리_sj
        if not user_input and " ":
            self.feedback_var.set("빈칸에 답을 입력해주세요.")
            return

        # 0610_한국어 외 입력 예외 처리_sj
        if not any("\uac00" <= c <= "\ud7a3" for c in user_input):
            self.feedback_var.set("한국어로 입력해주세요.")
            return

        self.checked = True
        self.total += 1

        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")

        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])


    # 0610_객관식 선택_sj
    def check_choice(self, index: int) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        chosen = self.current_choices[index]
        for btn in self.choice_buttons:
            btn.config(state="disabled")  # 선택 후 전체 버튼 비활성화
        if chosen == self.current.meaning:
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
