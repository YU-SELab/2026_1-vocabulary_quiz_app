from __future__ import annotations

import json
import os
import random

import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.all_words=list(words)
        self.words=list(words)
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.wrong_words = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x360")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="Mode: Normal")

        top_frame = ttk.Frame(root)
        top_frame.pack(fill=tk.X, padx=10, pady=(10, 0))
        ttk.Label(top_frame, textvariable=self.score_var).pack(side=tk.LEFT)
        ttk.Label(top_frame, textvariable=self.mode_var, foreground="blue").pack(side=tk.RIGHT)

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", lambda e: self.check_current())

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)

        self.next_button = ttk.Button(buttons, text="다음", command=self.next_word)
        self.next_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var, foreground="red").pack(pady=8)

        bottom_frame = ttk.Frame(root)
        bottom_frame.pack(pady=(0, 10))

        self.review_btn = ttk.Button(bottom_frame, text="오답 복습", command=self.toggle_review_mode)
        self.review_btn.pack(side=tk.LEFT, padx=6)

        self.exit_review_btn = ttk.Button(bottom_frame, text="일반 모드", command=self.exit_review_mode)
        self.exit_review_btn.pack(side=tk.LEFT, padx=6)

        ttk.Button(bottom_frame, text="저장", command=self.save_progress).pack(side=tk.LEFT, padx=6)
        ttk.Button(bottom_frame, text="불러오기", command=self.load_progress).pack(side=tk.LEFT, padx=6)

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

        user_input = self.answer_entry.get().strip()
        if not user_input:
            return

        self.checked = True
        self.total += 1

        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            self.feedback_var.configure(foreground="green")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            self.feedback_var.configure(foreground="red")

            if self.current not in self.wrong_words:
                self.wrong_words.append(self.current)

        self.update_score_display()
        self.check_button.state(["disabled"])

    def update_score_display(self) -> None:
            self.score_var.set(f"Score: {self.score}/{self.total}")

    def toggle_review_mode(self) -> None:
        if not self.wrong_words:
            messagebox.showinfo("Info", "아직 오답 노트에 단어가 없습니다.\n(No wrong words yet.)")
            return


        if len(self.words) == len(self.wrong_words):
            messagebox.showinfo("Info", "이미 오답 복습 모드입니다.")
            return


        self.words = list(self.wrong_words)
        self.mode_var.set("Mode: Reviewing Errors")
        self.score = 0
        self.total = 0
        self.update_score_display()
        messagebox.showinfo("Mode Switched", f"오답 복습 모드로 전환되었습니다.\n총 {len(self.words)}개 단어.")
        self.next_word()

    def exit_review_mode(self) -> None:
        # 恢复所有单词
        self.words = list(self.all_words)
        self.mode_var.set("Mode: Normal")
        self.next_word()


    def save_progress(self) -> None:
        data = {
            "score": self.score,
            "total": self.total,
            "wrong_words": [w.term for w in self.wrong_words]
        }
        try:
            with open("quiz_save.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Success", "진도가 저장되었습니다! (Progress Saved)")
        except Exception as e:
            messagebox.showerror("Error", f"저장 실패: {e}")

    def load_progress(self) -> None:
        if not os.path.exists("quiz_save.json"):
            messagebox.showwarning("Warning", "저장된 파일이 없습니다.\n(No save file found)")
            return

        try:
            with open("quiz_save.json", "r", encoding="utf-8") as f:
                data = json.load(f)

            self.score = data.get("score", 0)
            self.total = data.get("total", 0)
            self.update_score_display()

            # 尝试恢复错题本 (通过匹配 term)
            saved_wrong_terms = data.get("wrong_words", [])
            self.wrong_words = [w for w in self.all_words if w.term in saved_wrong_terms]

            messagebox.showinfo("Success", "진도를 불러왔습니다! (Progress Loaded)")
            if self.wrong_words:
                self.review_btn.config(state="normal")
            else:
                self.review_btn.config(state="disabled")

        except Exception as e:
            messagebox.showerror("Error", f"불러오기 실패: {e}")