import tkinter as tk
from tkinter import ttk, messagebox
import random
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        
        self.time_left = 10
        self.timer_id = None

        root.title("Vocabulary Time Attack")
        root.geometry("400x300")
        
        self.label_timer = tk.Label(root, text="남은 시간: 10초", font=("NanumGothic", 14), fg="red")
        self.label_timer.pack(pady=10)

        self.word_var = tk.StringVar(value="시작!")
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack(pady=20)

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=10)
        self.answer_entry.bind('<Return>', lambda e: self.check_current()) 

        ttk.Button(root, text="채점", command=self.check_current).pack(pady=10)
        
        self.next_word()

    def start_timer(self):
        if self.timer_id: self.root.after_cancel(self.timer_id)
        self.time_left = 10
        self.update_timer()

    def update_timer(self):
        if self.time_left > 0:
            self.label_timer.config(text=f"남은 시간: {self.time_left}초")
            self.time_left -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.label_timer.config(text="시간 초과!")
            self.process_timeout()

    def process_timeout(self):
        messagebox.showinfo("시간 초과", "시간이 끝났습니다! 다음 문제로 넘어갑니다.")
        self.next_word()

    def next_word(self) -> None:
        self.start_timer() 
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None: return
        
        if check_answer(self.current, self.answer_entry.get()):
            messagebox.showinfo("정답", "맞았습니다!")
        else:
            messagebox.showinfo("오답", f"틀렸습니다! 정답은 {self.current.meaning}입니다.")
        
        self.next_word()
        
