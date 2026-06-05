from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root

        # 기본 단어장
        self.default_words = words

        # 실제 퀴즈에 사용할 단어장
        self.words = words

        # 현재 퀴즈 모드: "default" 또는 "custom"
        self.quiz_mode = "default"

        # 사용자가 직접 추가한 단어장
        self.custom_words: list[Word] = []

        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        self.root.title("Vocabulary Quiz")
        self.root.geometry("520x360")
        self.root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        self.mode_var = tk.StringVar(value="현재 단어장: 기본 단어장")

        self.show_quiz_screen()

    def clear_screen(self) -> None:
        """현재 창에 배치된 모든 위젯 제거"""
        for widget in self.root.winfo_children():
            widget.destroy()

    def reset_quiz_state(self) -> None:
        """퀴즈 점수와 현재 상태 초기화"""
        self.current = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.feedback_var.set("")

    def show_quiz_screen(self) -> None:
        """기본 퀴즈 화면"""
        self.clear_screen()

        ttk.Label(self.root, text="영단어").pack(pady=(16, 4))

        ttk.Label(
            self.root,
            textvariable=self.word_var,
            font=("NanumGothic", 24),
        ).pack()

        self.answer_entry = ttk.Entry(self.root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(self.root)
        buttons.pack(pady=6)

        self.check_button = ttk.Button(
            buttons,
            text="채점",
            command=self.check_current,
        )
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="다음",
            command=self.next_word,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Label(self.root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(self.root, textvariable=self.score_var).pack()
        ttk.Label(self.root, textvariable=self.mode_var).pack(pady=(4, 0))

        bottom_buttons = ttk.Frame(self.root)
        bottom_buttons.pack(pady=12)

        ttk.Button(
            bottom_buttons,
            text="나만의 단어장",
            command=self.show_custom_wordbook_screen,
        ).pack(side=tk.LEFT, padx=6)

        if self.quiz_mode == "default":
            ttk.Button(
                bottom_buttons,
                text="나만의 단어장으로 퀴즈",
                command=self.start_custom_quiz,
            ).pack(side=tk.LEFT, padx=6)
        else:
            ttk.Button(
                bottom_buttons,
                text="기본 단어장으로 퀴즈",
                command=self.start_default_quiz,
            ).pack(side=tk.LEFT, padx=6)

        self.next_word()

    def start_default_quiz(self) -> None:
        """기본 단어장으로 퀴즈 시작"""
        self.words = self.default_words
        self.quiz_mode = "default"
        self.mode_var.set("현재 단어장: 기본 단어장")
        self.reset_quiz_state()
        self.show_quiz_screen()

    def start_custom_quiz(self) -> None:
        """사용자가 추가한 단어들로 퀴즈 시작"""
        if not self.custom_words:
            messagebox.showwarning(
                "단어장 비어 있음",
                "먼저 단어를 하나 이상 추가하세요.",
            )
            return

        self.words = self.custom_words
        self.quiz_mode = "custom"
        self.mode_var.set("현재 단어장: 나만의 단어장")
        self.reset_quiz_state()
        self.show_quiz_screen()

    def next_word(self) -> None:
        """다음 단어 출제"""
        try:
            self.current = draw_word(self.words, self.rng)
        except ValueError:
            self.current = None
            self.word_var.set("단어장이 비어 있습니다.")
            self.feedback_var.set("")
            return

        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        """현재 단어 채점"""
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

    def show_custom_wordbook_screen(self) -> None:
        """화면 1: 나만의 단어장 화면"""
        self.clear_screen()

        ttk.Label(
            self.root,
            text="나만의 단어장",
            font=("NanumGothic", 20),
        ).pack(pady=(20, 10))

        list_frame = ttk.Frame(self.root)
        list_frame.pack(pady=8, fill=tk.BOTH, expand=True)

        self.custom_word_listbox = tk.Listbox(
            list_frame,
            width=42,
            height=8,
            font=("NanumGothic", 12),
        )
        self.custom_word_listbox.pack()

        self.refresh_custom_word_listbox()

        buttons = ttk.Frame(self.root)
        buttons.pack(pady=12)

        ttk.Button(
            buttons,
            text="단어 추가",
            command=self.show_add_word_screen,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="선택 삭제",
            command=self.delete_selected_custom_word,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="완료",
            command=self.start_custom_quiz,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="돌아가기",
            command=self.show_quiz_screen,
        ).pack(side=tk.LEFT, padx=6)

    def refresh_custom_word_listbox(self) -> None:
        """화면 1의 단어 목록 갱신"""
        self.custom_word_listbox.delete(0, tk.END)

        if not self.custom_words:
            self.custom_word_listbox.insert(tk.END, "아직 추가한 단어가 없습니다.")
            return

        for index, word in enumerate(self.custom_words, start=1):
            self.custom_word_listbox.insert(
                tk.END,
                f"{index}. {word.term} - {word.meaning}",
            )

    def delete_selected_custom_word(self) -> None:
        """사용자 단어장에서 선택한 단어 삭제"""
        if not self.custom_words:
            messagebox.showwarning(
                "삭제 불가",
                "삭제할 단어가 없습니다.",
            )
            return

        selection = self.custom_word_listbox.curselection()

        if not selection:
            messagebox.showwarning(
                "선택 필요",
                "삭제할 단어를 먼저 선택하세요.",
            )
            return

        selected_index = selection[0]
        deleted_word = self.custom_words.pop(selected_index)

        self.refresh_custom_word_listbox()

        messagebox.showinfo(
            "삭제 완료",
            f"{deleted_word.term} - {deleted_word.meaning} 단어를 삭제했습니다.",
        )

    def show_add_word_screen(self) -> None:
        """화면 2: 단어 입력 화면"""
        self.clear_screen()

        ttk.Label(
            self.root,
            text="단어 추가",
            font=("NanumGothic", 20),
        ).pack(pady=(24, 16))

        form = ttk.Frame(self.root)
        form.pack(pady=8)

        ttk.Label(form, text="영단어").grid(row=0, column=0, padx=6, pady=8)
        self.term_entry = ttk.Entry(form, font=("NanumGothic", 12), width=24)
        self.term_entry.grid(row=0, column=1, padx=6, pady=8)

        ttk.Label(form, text="한국어 뜻").grid(row=1, column=0, padx=6, pady=8)
        self.meaning_entry = ttk.Entry(form, font=("NanumGothic", 12), width=24)
        self.meaning_entry.grid(row=1, column=1, padx=6, pady=8)

        buttons = ttk.Frame(self.root)
        buttons.pack(pady=16)

        ttk.Button(
            buttons,
            text="추가",
            command=self.add_custom_word,
        ).pack(side=tk.LEFT, padx=6)

        ttk.Button(
            buttons,
            text="취소",
            command=self.show_custom_wordbook_screen,
        ).pack(side=tk.LEFT, padx=6)

        self.term_entry.focus()

    def add_custom_word(self) -> None:
        """사용자 단어장에 단어 추가"""
        term = self.term_entry.get().strip()
        meaning = self.meaning_entry.get().strip()

        if not term or not meaning:
            messagebox.showwarning(
                "입력 오류",
                "영단어와 한국어 뜻을 모두 입력하세요.",
            )
            return

        self.custom_words.append(Word(term=term, meaning=meaning))

        messagebox.showinfo(
            "추가 완료",
            f"{term} - {meaning} 단어가 추가되었습니다.",
        )

        self.term_entry.delete(0, tk.END)
        self.meaning_entry.delete(0, tk.END)
        self.term_entry.focus()