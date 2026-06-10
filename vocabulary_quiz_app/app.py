from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font
from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  # 팝업창 생성을 위해 root 저장
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        
        # 오답 통계 저장용 딕셔너리 
        # 구조: { "단어": {"meaning": "뜻", "wrong": 오답횟수, "total": 등장횟수} }
        self.word_stats = {} 

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")  # 아래 버튼 들어갈 자리를 위해 창 세로 길이를 조금 늘림
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        
        # 색상 변경을 위해 라벨 분리
        self.word_label = ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24))
        self.word_label.pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        
        # 1번째 기능: 엔터키 연동
        self.answer_entry.bind("<Return>", self.check_current)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()
        
        # 3번째 기능: 오른쪽 아래 오답 리스트 버튼 추가
        self.bottom_frame = ttk.Frame(root)
        self.bottom_frame.pack(side=tk.BOTTOM, anchor=tk.SE, padx=12, pady=12)
        
        self.wrong_btn = ttk.Button(self.bottom_frame, text="오답 리스트", command=self.show_wrong_list)
        self.wrong_btn.state(["disabled"])  # 처음엔 오답이 없으므로 비활성화
        self.wrong_btn.pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        
        # 다음 단어일 때 글자색 검은색으로 초기화
        self.word_label.configure(foreground="black")
        
        # 단어 등장 횟수 기록
        if self.current.term not in self.word_stats:
            self.word_stats[self.current.term] = {"meaning": self.current.meaning, "wrong": 0, "total": 0}
        self.word_stats[self.current.term]["total"] += 1

    def check_current(self, event=None) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            self.word_label.configure(foreground="blue")  # 2번째 기능: 정답 파란색
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            self.word_label.configure(foreground="red")   # 2번째 기능: 오답 빨간색
            
            # 오답 횟수 증가 및 오답 리스트 버튼 활성화
            self.word_stats[self.current.term]["wrong"] += 1
            self.wrong_btn.state(["!disabled"])
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        
    def show_wrong_list(self) -> None:
        # 오답 리스트 팝업창 생성
        top = tk.Toplevel(self.root)
        top.title("오답 리스트")
        top.geometry("350x250")
        
        # 표(Treeview) 생성
        columns = ("word", "meaning", "count")
        tree = ttk.Treeview(top, columns=columns, show="headings")
        tree.heading("word", text="단어")
        tree.heading("meaning", text="의미")
        tree.heading("count", text="오답/등장 횟수")
        
        # 열 너비 및 가운데 정렬 설정
        tree.column("word", width=100, anchor=tk.CENTER)
        tree.column("meaning", width=120, anchor=tk.CENTER)
        tree.column("count", width=100, anchor=tk.CENTER)
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 오답 횟수가 1 이상인 단어만 표에 삽입
        for term, data in self.word_stats.items():
            if data["wrong"] > 0:
                count_str = f'{data["wrong"]} / {data["total"]}'
                tree.insert("", tk.END, values=(term, data["meaning"], count_str))