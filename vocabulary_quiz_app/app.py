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

        # 학습한 단어 결과를 누적할 리스트 및 버튼 생성
        self.history = []
        ttk.Button(root, text="기록 보기", command=self.show_history).pack(pady=(12, 0))
        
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
            result_status = "O"
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            result_status = "X"
        
        # 채점이 끝난 직후 결과를 리스트에 누적 저장
        self.history.append({
            "term": self.current.term,
            "meaning": self.current.meaning,
            "user_ans": user_input if user_input.strip() else "(공백 제출)",
            "status": result_status
        })
        
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def show_history(self) -> None:
        """지금까지 사용자가 학습한 단어 내역을 별도 팝업창(Toplevel)으로 보여줍니다."""
        # 메인 창 위에 독립적으로 띄울 서브 레이어 윈도우 생성
        history_window = tk.Toplevel()
        history_window.title("학습한 단어 기록")
        history_window.geometry("500x350")
        history_window.resizable(False, False)
        
        # 팝업창이 메인 창 뒤로 숨거나 흐름이 꼬이지 않도록 윈도우 포커스를 독점 고정합니다.
        history_window.transient(self.answer_entry.master)
        history_window.grab_set()
        
        ttk.Label(history_window, text="📊 이번 세션 학습 기록", font=("NanumGothic", 14, "bold")).pack(pady=10)
        
        # 다중 열 데이터를 엑셀 표 형태로 정돈하여 가독성을 높이기 위해 Treeview 위젯을 사용합니다.
        columns = ("english", "korean", "my_answer", "result")
        tree = ttk.Treeview(history_window, columns=columns, show="headings", height=10)
        tree.pack(padx=15, pady=5, fill=tk.BOTH, expand=True)
        
        tree.heading("english", text="영단어")
        tree.heading("korean", text="뜻")
        tree.heading("my_answer", text="내가 쓴 답")
        tree.heading("result", text="결과")
        
        tree.column("english", width=110, anchor="center")
        tree.column("korean", width=160, anchor="center")
        tree.column("my_answer", width=110, anchor="center")
        tree.column("result", width=60, anchor="center")
        
        # 퀴즈 세션 동안 self.history 데이터 구조에 누적되었던 학습 기록을 순서대로 표에 삽입합니다.
        for item in self.history:
            tree.insert("", tk.END, values=(item["term"], item["meaning"], item["user_ans"], item["status"]))
            
        ttk.Button(history_window, text="확인 및 닫기", command=history_window.destroy).pack(pady=12)
        
