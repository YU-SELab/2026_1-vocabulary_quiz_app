from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word
from vocabulary_quiz_app.score_history import QuizResult, load_results, save_result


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
        root.geometry("420x320")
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
        ttk.Button(buttons, text="결과 저장", command=self.save_score).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        ttk.Button(root, text="📋 이전 기록 보기", command=self.show_history).pack(pady=(10, 0))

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

    def save_score(self) -> None:
        """현재까지의 점수를 파일에 저장한다."""
        if self.total == 0:
            messagebox.showinfo("알림", "아직 푼 문제가 없습니다.")
            return
        result = QuizResult.create(self.score, self.total)
        save_result(result)
        messagebox.showinfo(
            "저장 완료",
            f"결과가 저장되었습니다!\n"
            f"날짜: {result.date}\n"
            f"점수: {result.score}/{result.total} ({result.accuracy_percent()})",
        )

    def show_history(self) -> None:
        """이전 학습 기록을 새 창에 표시한다."""
        results = load_results()

        win = tk.Toplevel()
        win.title("학습 기록")
        win.geometry("460x320")
        win.resizable(False, False)

        ttk.Label(win, text="📋 학습 기록", font=("NanumGothic", 14)).pack(pady=(12, 6))

        if not results:
            ttk.Label(win, text="저장된 기록이 없습니다.").pack(pady=20)
            return

        frame = ttk.Frame(win)
        frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        cols = ("날짜", "점수", "정답률")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=10)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, anchor=tk.CENTER, width=140)

        # 최신 기록이 위에 오도록 역순 표시
        for r in reversed(results):
            tree.insert("", tk.END, values=(r.date, f"{r.score}/{r.total}", r.accuracy_percent()))

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Button(win, text="닫기", command=win.destroy).pack(pady=8)
