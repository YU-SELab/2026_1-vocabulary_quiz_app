from __future__ import annotations

import csv
import random
import tkinter as tk
from tkinter import ttk, font, filedialog, messagebox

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
        root.geometry("420x330")  # 추가: 하단 버튼을 위해 세로 길이 소폭 확장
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

        # 추가: 외부 단어장 불러오기 버튼 프레임
        extra_buttons = ttk.Frame(root)
        extra_buttons.pack(pady=6)
        ttk.Button(extra_buttons, text="📂 내 단어장 불러오기 (CSV)", command=self.load_custom_csv).pack()

        self.next_word()

    # 추가: CSV 파일 선택 및 데이터 파싱 로직
    def load_custom_csv(self) -> None:
        file_path = filedialog.askopenfilename(
            title="단어장 파일 선택",
            filetypes=[("CSV Files", "*.csv"), ("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if not file_path:
            return
            
        new_words = []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                for row in reader:
                    # 빈 줄이거나 열이 2개가 아닌 경우 건너뜀 (안전성 확보)
                    if len(row) >= 2:
                        term, meaning = row[0].strip(), row[1].strip()
                        if term and meaning:
                            new_words.append(Word(term=term, meaning=meaning))
                            
            if not new_words:
                messagebox.showwarning("경고", "유효한 단어가 없습니다.\n'영단어,한국어뜻' 형식인지 확인해주세요.")
                return
                
            # 단어 리스트 교체 및 퀴즈 초기화
            self.words = new_words
            self.score = 0
            self.total = 0
            self.score_var.set(f"Score: {self.score}/{self.total}")
            messagebox.showinfo("알림", f"총 {len(self.words)}개의 단어를 성공적으로 불러왔습니다!")
            self.next_word()
            
        except Exception as e:
            messagebox.showerror("에러", f"파일을 읽는 중 오류가 발생했습니다:\n{e}")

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