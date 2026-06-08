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
        self.max_questions = 5
        self.wrong_list: list[Word] = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x400")
        root.resizable(False, False)

        self.setup_frame = ttk.Frame(root)
        self.setup_frame.pack(pady=50)

        ttk.Label(self.setup_frame, text="몇 문제를 풀겠습니까? (1~10):").pack(pady=10)
        
        self.count_entry = ttk.Entry(self.setup_frame, width=12)
        self.count_entry.insert(0, "5")
        self.count_entry.pack(pady=5)

        ttk.Button(self.setup_frame, text="퀴즈 시작", command=self.start_quiz).pack(pady=15)

        self.quiz_frame = ttk.Frame(root)

        self.word_var = tk.StringVar(value="")
        self.feedback_var = tk.StringVar(value="")
        self.hint_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(self.quiz_frame, text="영단어").pack(pady=(16, 4))
        ttk.Label(self.quiz_frame, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(self.quiz_frame, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(self.quiz_frame)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        
        self.hint_button = ttk.Button(buttons, text="힌트", command=self.show_hint)
        self.hint_button.pack(side=tk.LEFT, padx=6)

        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(self.quiz_frame, textvariable=self.hint_var, foreground="darkblue").pack(pady=4)
        ttk.Label(self.quiz_frame, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(self.quiz_frame, textvariable=self.score_var).pack()

        self.end_page = ttk.Frame(root)
        self.result_label = ttk.Label(self.end_page, text="", font=("NanumGothic", 14, "bold"))
        self.result_label.pack(pady=10)
        
        ttk.Label(self.end_page, text="[오답 노트]").pack(pady=2)
        self.wrong_box = tk.Listbox(self.end_page, width=40, height=8, font=("NanumGothic", 10))
        self.wrong_box.pack(pady=5)

    def start_quiz(self) -> None:
        try:
            chosen_count = int(self.count_entry.get().strip())
            total_words = len(self.words)
            
            if chosen_count < 1 or chosen_count > total_words:
                messagebox.showwarning("경고", f"1부터 {total_words} 사이의 숫자를 입력해주세요.")
                return
                
            self.max_questions = chosen_count
            self.setup_frame.pack_forget()
            self.quiz_frame.pack(fill="both", expand=True)
            self.next_word()
            
        except ValueError:
            messagebox.showwarning("경고", "올바른 숫자를 입력해주세요.")

    def next_word(self) -> None:
        if self.total >= self.max_questions:
            self.quiz_frame.pack_forget()
            self.end_page.pack(fill="both", expand=True)
            self.result_label.configure(text=f"최종 점수: {self.score} / {self.total}")
            
            if not self.wrong_list:
                self.wrong_box.insert(tk.END, "틀린 문제가 없습니다! 만점!")
            else:
                for w in self.wrong_list:
                    self.wrong_box.insert(tk.END, f"X {w.term} : {w.meaning}")
            return

        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.hint_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.hint_button.state(["!disabled"])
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
            self.wrong_list.append(self.current)
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        self.hint_button.state(["disabled"])

        if self.total >= self.max_questions:
            self.next_button.configure(text="결과 보기")

    def show_hint(self) -> None:
        if self.current is None or self.checked:
            return
        
        length = len(self.current.meaning.strip())
        if length > 0:
            self.hint_var.set(f"힌트: 정답은 {length}글자입니다.")
        
        self.hint_button.state(["disabled"])