from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox 

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
    
        self.time_left = 15
        self.timer_id: str | None = None
        self.incorrect_words: list[Word] = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("450x350")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.timer_var = tk.StringVar(value="남은 시간: 15초")
        self.hint_var = tk.StringVar(value="")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # 상단 타이머 라벨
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

        bottom_frame = ttk.Frame(root)
        bottom_frame.pack(pady=6)
        ttk.Button(bottom_frame, text="오답 노트 보기", command=self.show_review_note).pack(side=tk.LEFT, padx=6)
        # ------------------------

        ttk.Label(root, textvariable=self.hint_var, foreground="blue").pack(pady=2)
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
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
        
        self.time_left = 15
        self.timer_var.set(f"남은 시간: {self.time_left}초")
        self.update_timer()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
            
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
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)
                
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

    def update_timer(self) -> None:
        if self.checked:
            return
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(f"남은 시간: {self.time_left}초")
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.checked = True
            self.total += 1
            self.feedback_var.set(f"시간 초과! 정답은 '{self.current.meaning}'입니다.")
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)
            self.score_var.set(f"Score: {self.score}/{self.total}")
            self.check_button.state(["disabled"])
            self.hint_button.state(["disabled"])
    def show_review_note(self) -> None:
        if not self.incorrect_words:
            messagebox.showinfo("오답 노트", "틀린 단어가 없습니다! 아주 훌륭합니다.")
            return
        
        review_window = tk.Toplevel(self.root)
        review_window.title("오답 노트")
        review_window.geometry("350x300")
        
        ttk.Label(review_window, text="내가 틀린 영단어 목록", font=("NanumGothic", 12, "bold")).pack(pady=10)
        
        text_area = tk.Text(review_window, width=40, height=15, font=("NanumGothic", 10))
        text_area.pack(pady=5, padx=10)
        
        for i, word in enumerate(self.incorrect_words, 1):
            text_area.insert(tk.END, f"{i}. {word.term} : {word.meaning}\n")
            
        text_area.configure(state="disabled")