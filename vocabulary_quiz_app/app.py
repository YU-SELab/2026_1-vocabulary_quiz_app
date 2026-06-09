from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox # Added messagebox for pool warnings

from quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # New: Track incorrect words and the current review mode state
        self.incorrect_words: list[Word] = []
        self.review_mode_var = tk.BooleanVar(value=False)

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320") # Slightly increased height to comfortably fit the checkbutton
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # New: Incorrect pool status text variable
        self.review_status_var = tk.StringVar(value="틀린 단어: 0개")

        # New: Mode switching UI (Review Mode Toggle Checkbutton)
        mode_frame = ttk.Frame(root)
        mode_frame.pack(pady=(10, 0))
        self.review_chk = ttk.Checkbutton(
            mode_frame, 
            textvariable=self.review_status_var, 
            variable=self.review_mode_var,
            command=self.on_toggle_review_mode
        )
        self.review_chk.pack()

        ttk.Label(root, text="영단어").pack(pady=(10, 4))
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
        # New: Determine which word pool to pull from based on the active mode
        active_pool = self.incorrect_words if self.review_mode_var.get() else self.words
        
        # New: Corner case safety check if the user cleared the incorrect pool while reviewing
        if not active_pool:
            if self.review_mode_var.get():
                messagebox.showinfo("복습 완료", "모든 오답을 마스터했습니다! 일반 모드로 돌아갑니다.")
                self.review_mode_var.set(False)
                self.on_toggle_review_mode()
                return
            else:
                self.word_var.set("단어장이 비어 있습니다.")
                return

        self.current = draw_word(active_pool, self.rng)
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
            
            # New: If correct inside Review Mode, remove the word from the review list
            if self.review_mode_var.get() and self.current in self.incorrect_words:
                self.incorrect_words.remove(self.current)
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            
            # New: If answer is incorrect, add it to our tracking pool if it isn't already inside
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)

        # Update UI text components reflecting score and pool size changes
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.review_status_var.set(f"오답 복습 모드 (틀린 단어: {len(self.incorrect_words)}개)")
        self.check_button.state(["disabled"])

    # New: Event handler called when checking/unchecking the box
    def on_toggle_review_mode(self) -> None:
        # If trying to turn on review mode, make sure there are actually words to review!
        if self.review_mode_var.get() and not self.incorrect_words:
            messagebox.showwarning("주의", "아직 틀린 단어가 없습니다! 일반 학습을 먼저 진행하세요.")
            self.review_mode_var.set(False) # Turn the checkbox toggle back off
            return
        
        # Sync label string to contextual status
        if self.review_mode_var.get():
            self.review_status_var.set(f"오답 복습 모드 (틀린 단어: {len(self.incorrect_words)}개)")
        else:
            self.review_status_var.set(f"일반 학습 중 (틀린 단어: {len(self.incorrect_words)}개)")
            
        # Instantly load a new word from the chosen pool state
        self.next_word()