from __future__ import annotations

import json
import os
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
        self.wrong_words_session: list[Word] = []  # 추가: 이번 세션에서 틀린 단어 추적

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x330")  # 수정: 하단 버튼 추가를 위해 세로 길이 확장 (280 -> 330)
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

        # 추가: 오답 노트 저장 및 복습 버튼 프레임
        extra_buttons = ttk.Frame(root)
        extra_buttons.pack(pady=6)
        ttk.Button(extra_buttons, text="💾 오답 저장", command=self.save_wrong_answers).pack(side=tk.LEFT, padx=6)
        ttk.Button(extra_buttons, text="🔄 오답 복습", command=self.load_review_mode).pack(side=tk.LEFT, padx=6)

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
            # 추가: 오답일 경우 세션 리스트에 추가 (중복 방지)
            if self.current not in self.wrong_words_session:
                self.wrong_words_session.append(self.current)
                
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    # 추가: 오답 노트 JSON 파일로 저장
    def save_wrong_answers(self) -> None:
        if not self.wrong_words_session:
            messagebox.showinfo("알림", "현재 저장할 오답이 없습니다.")
            return
        
        file_path = "wrong_answers.json"
        wrong_data = []
        
        # 기존 파일이 있으면 읽어와서 누적 저장
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                try:
                    wrong_data = json.load(f)
                except json.JSONDecodeError:
                    pass
        
        # 딕셔너리로 변환하여 중복 단어 방지
        wrong_dict = {item['term']: item['meaning'] for item in wrong_data}
        for word in self.wrong_words_session:
            wrong_dict[word.term] = word.meaning
            
        save_data = [{"term": k, "meaning": v} for k, v in wrong_dict.items()]
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
            
        messagebox.showinfo("알림", "오답 노트가 성공적으로 저장되었습니다!")

    # 추가: 오답 복습 모드 불러오기
    def load_review_mode(self) -> None:
        file_path = "wrong_answers.json"
        if not os.path.exists(file_path):
            messagebox.showwarning("경고", "저장된 오답 노트가 없습니다.\n먼저 퀴즈를 풀고 오답을 저장해주세요.")
            return
            
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                wrong_data = json.load(f)
            except json.JSONDecodeError:
                messagebox.showerror("에러", "오답 노트 파일을 읽을 수 없습니다.")
                return
        
        if not wrong_data:
            messagebox.showinfo("알림", "오답 노트가 비어있습니다.")
            return
            
        # 기존 단어 리스트를 오답 리스트로 덮어쓰기
        self.words = [Word(term=item['term'], meaning=item['meaning']) for item in wrong_data]
        self.score = 0
        self.total = 0
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.wrong_words_session = []  # 새 복습 세션이므로 추적 초기화
        
        messagebox.showinfo("알림", f"총 {len(self.words)}개의 단어로\n오답 복습 모드를 시작합니다!")
        self.next_word()
