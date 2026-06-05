from __future__ import annotations

import random
import tkinter as tk
from tkinter import font, messagebox, ttk

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:

    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # 기본 폰트 설정
        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz & Manager")
        # 단어 관리 영역이 추가되므로 세로 창 크기를 조금 늘렸습니다 (280 -> 520)
        root.geometry("450x520")
        root.resizable(False, False)

        # 변수 초기화
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        # ================= [ 1. 퀴즈 영역 (기존 기능) ] =================
        quiz_frame = ttk.LabelFrame(root, text=" 퀴즈 플레이어 ", padding=10)
        quiz_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(quiz_frame, text="영단어").pack(pady=(5, 2))
        ttk.Label(
            quiz_frame, textvariable=self.word_var, font=("NanumGothic", 24)
        ).pack()

        self.answer_entry = ttk.Entry(quiz_frame, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=10, ipadx=6, ipady=4)

        buttons = ttk.Frame(quiz_frame)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(
            buttons, text="채점", command=self.check_current
        )
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(quiz_frame, textvariable=self.feedback_var).pack(pady=4)
        ttk.Label(quiz_frame, textvariable=self.score_var).pack(pady=2)

        # ================= [ 2. 단어 관리 영역 (신규 기능) ] =================
        manager_frame = ttk.LabelFrame(root, text=" 단어 추가 및 삭제 ", padding=10)
        manager_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # 단어 입력 폼 (추가)
        input_frame = ttk.Frame(manager_frame)
        input_frame.pack(fill="x", pady=5)

        ttk.Label(input_frame, text="단어:").grid(row=0, column=0, sticky="w")
        self.new_term_entry = ttk.Entry(input_frame, width=15)
        self.new_term_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="뜻:").grid(row=0, column=2, sticky="w")
        self.new_meaning_entry = ttk.Entry(input_frame, width=15)
        self.new_meaning_entry.grid(row=0, column=3, padx=5, pady=2)

        ttk.Button(input_frame, text="추가", command=self.add_word).grid(
            row=0, column=4, padx=5
        )

        # 단어 목록 창 및 삭제 버튼 (삭제)
        list_frame = ttk.Frame(manager_frame)
        list_frame.pack(fill="both", expand=True, pady=5)

        # 단어 목록을 보여줄 리스트박스
        self.word_listbox = tk.Listbox(list_frame, height=6, font=("NanumGothic", 10))
        self.word_listbox.pack(side=tk.LEFT, fill="both", expand=True)

        # 스크롤바 연결
        scrollbar = ttk.Scrollbar(list_frame, orientation="vertical", command=self.word_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        self.word_listbox.config(yscrollcommand=scrollbar.set)

        ttk.Button(manager_frame, text="선택한 단어 삭제", command=self.delete_word).pack(pady=5)

        # 리스트박스 초기 데이터 채우기 및 첫 단어 출제
        self.update_word_listbox()
        self.next_word()

    # ------------------ [ 기존 퀴즈 로직 메서드 ] ------------------
    def next_word(self) -> None:
        if not self.words:
            self.word_var.set("단어장이 비었습니다.")
            self.check_button.state(["disabled"])
            return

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

    # ------------------ [ 신규 추가 관리 메서드 ] ------------------
    def update_word_listbox(self) -> None:
        """현재 단어장 목록을 UI 리스트박스에 갱신합니다."""
        self.word_listbox.delete(0, tk.END)
        for word in self.words:
            self.word_listbox.insert(tk.END, f"{word.term} : {word.meaning}")

    def add_word(self) -> None:
        """사용자가 입력한 단어를 단어장에 추가합니다."""
        term = self.new_term_entry.get().strip()
        meaning = self.new_meaning_entry.get().strip()

        if not term or not meaning:
            messagebox.showwarning("입력 오류", "단어와 뜻을 모두 입력해주세요.")
            return

        # 중복 단어 검사 (선택 사항)
        if any(w.term.lower() == term.lower() for w in self.words):
            messagebox.showwarning("중복 오류", "이미 존재하느 단어입니다.")
            return

        # 새 Word 객체 생성 후 리스트에 주입
        new_word = Word(term=term, meaning=meaning)
        self.words.append(new_word)

        # UI 반영 및 입력창 초기화
        self.update_word_listbox()
        self.new_term_entry.delete(0, tk.END)
        self.new_meaning_entry.delete(0, tk.END)
        
        # 만약 단어장이 비어있다가 처음 추가된 경우라면 바로 퀴즈 활성화
        if len(self.words) == 1:
            self.next_word()

    def delete_word(self) -> None:
        """리스트박스에서 선택된 단어를 단어장에서 삭제합니다."""
        selected_index = self.word_listbox.curselection()
        
        if not selected_index:
            messagebox.showwarning("선택 오류", "삭제할 단어를 목록에서 선택해주세요.")
            return

        idx = selected_index[0]
        deleted_word = self.words.pop(idx) # 리스트에서 빼기

        # UI 리스트박스 갱신
        self.update_word_listbox()

        # 만약 삭제한 단어가 현재 출제된 문제였다면 다음 문제로 패스
        if self.current and self.current.term == deleted_word.term:
            self.next_word()