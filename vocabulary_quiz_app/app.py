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
        self.wrong_words: list[Word] = []                                                                   # 틀린 단어를 담을 리스트 추가

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x380")                                                                            # 버튼 추가를 위한 공간 확장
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

        #틀린 단어 확인 버튼 추가
        self.wrong_list_button = ttk.Button(root, text="틀린 단어 보기", command=self.show_wrong_words)
        self.wrong_list_button.pack(pady=(10,0))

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
            self.wrong_words.append(self.current)                                                           #틀린 단어를 리스트에 추가
            
            if self.current not in self.wrong_words:                                                        #중복 방지
                self.wrong_words.append(self.current) 
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    # 새 창에서 틀린 단어를 보여주는 메소드
    def show_wrong_words(self) -> None:
        win = tk.Toplevel()                                                                                 #새 창 생성
        win.title("틀린 단어 리스트")
        win.geometry("300x400")
        win.resizable(False,False)

        ttk.Label(win, text="이번에 틀린 단어", font=("NanumGothic", 12,"bold")).pack(pady=10)              #상단 제목 레이블

        if not self.wrong_words:                                                                            #틀린 단어가 없을 때
            ttk.Label(win,text="틀린 단어가 없습니다. 잘했어요", font=("NanumGothic",11)).pack(pady=10)
            return

        frame = ttk.Frame(win)                                                                               #스크롤바와 리스트박스를 담는 프레임
        frame.pack(fill=tk.BOTH, expand=True, padx=10,pady=5)

        scrollbar = ttk.Scrollbar(frame)                                                                     #스크롤바 생성
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("NanumGothic", 11))                  #리스트박스 생성
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        for idx, word in enumerate(self.wrong_words, 1):                                                     #리스트박스에 틀린 단어 추가
            listbox.insert(tk.END, f"{idx}. {word.term} - {word.meaning}")

        ttk.Button(win, text="닫기", command=win.destroy).pack(pady=10)