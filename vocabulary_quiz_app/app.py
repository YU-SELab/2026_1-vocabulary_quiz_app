from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  #루프 작동을 위함
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        
        self.lives = 3  #목숨 3개
        self.time_left = 10  #제한시간 10초

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar()

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)  #다음 버튼 제어를 위해 변수 선언
        self.next_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()
        self.start_timer_loop()

    def start_timer_loop(self) -> None:  #타이머 기능
        if self.lives > 0:
            if not self.checked:  #채점 전일 때만 시간이 줄어들고 화면이 갱신됨
                if self.time_left > 0:
                    self.time_left -= 1
                    self.score_var.set(f"Score: {self.score}  |  Life : {self.lives}  |  Time : {self.time_left}")
                else:  #시간 초과함
                    self.checked = True
                    self.time_out_process()
            
            self.root.after(1000, self.start_timer_loop)  #1초 뒤 다시 실행

    def time_out_process(self) -> None:
        self.lives -= 1  #시간 초과 시 수명차감
        self.feedback_var.set(f"시간 초과입니다! 정답: {self.current.meaning}")
        
        self.score_var.set(f"Score: {self.score}  |  Life : {self.lives}  |  Time : {self.time_left}")

        self.check_button.state(["disabled"])  #채점 버튼 비활성화
        self.next_button.state(["!disabled"])  #다음 버튼 활성화
        if self.lives <= 0: #수명없으면 게임오버
            self.game_over()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"]) #채점 버튼 활성화
        self.next_button.state(["disabled"]) #다음버튼 비활성화
        self.answer_entry.focus() #자동으로 입력창에 포커스를 맞춰줌
        
        self.time_left = 10  #타이머 리셋
        self.score_var.set(f"Score: {self.score}  |  Life : {self.lives}  |  Time : {self.time_left}")

    def check_current(self) -> None:
        if self.current is None or self.checked or self.lives <= 0: # 중복입력 방지
            return
        self.checked = True
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.lives -= 1  #틀렸을 때 수명차감
            self.feedback_var.set(f"오답입니다! 정답: {self.current.meaning}")
            
        self.check_button.state(["disabled"])
        self.next_button.state(["!disabled"])
        
        self.score_var.set(f"Score: {self.score}  |  Life : {self.lives}  |  Time : {self.time_left}")
        
        if self.lives <= 0:
            self.game_over()

    def game_over(self) -> None:  
        messagebox.showinfo("Game Over", f"게임 오버!\n최종 점수: {self.score}")
        self.root.destroy()  #창 닫고 프로그램 종료
        exit(0)