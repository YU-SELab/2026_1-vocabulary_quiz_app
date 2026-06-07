from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox, filedialog

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.incorrect_words: list[Word] = [] 

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x340") 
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

        ttk.Button(root, text="📝 오답노트 파일 저장", command=self.save_incorrect_note).pack(pady=4)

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
            self.incorrect_words.append(self.current) 
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def save_incorrect_note(self) -> None:
        if not self.incorrect_words:
            messagebox.showinfo("알림", "💯 틀린 단어가 없습니다! 오답노트가 생성되지 않습니다.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile="incorrect_vocabulary_note.txt",
            title="오답노트를 저장할 위치를 선택하세요"
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as file:
                    file.write("========= ❌ 단어 퀴즈 오답노트 =========\n")
                    file.write(f"📊 현재 학습 성적: {self.score}점 / {self.total}문제 중\n\n")
                    
                    # set() 대신 안전하게 중복을 제거하는 로직으로 변경했습니다.
                    unique_failures = []
                    for word in self.incorrect_words:
                        if word not in unique_failures:
                            unique_failures.append(word)

                    for idx, word in enumerate(unique_failures, 1):
                        file.write(f"{idx}. 영단어: {word.term:<15} | 💡 뜻: {word.meaning}\n")
                        
                    file.write("\n=========================================\n")
                    file.write("🔥 다음 테스트에서는 꼭 만점을 받아보세요! 🔥\n")
                    
                messagebox.showinfo("성공", "💾 오답노트가 지정된 경로에 성공적으로 저장되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"📁 파일 저장 중 에러가 발생했습니다: {e}")