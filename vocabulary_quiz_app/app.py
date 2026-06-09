from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

class MainPage(tk.Frame):

    def __init__(self, parent, app: VocabularyQuizApp) -> None:
        super().__init__(parent)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        self.tip_var = tk.StringVar(value="Enter: 채점하기, shift Enter: 힌트보기")

        ttk.Label(self, text="영단어").pack(pady=(16, 4))
        ttk.Label(self, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(self, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        self.answer_entry.bind("<Return>", lambda event: app.onEnterKeyPressed(self))
        self.answer_entry.bind("<Shift-Return>", lambda event: app.get_hint(self))

        buttons = ttk.Frame(self)
        buttons.pack(pady=6)

        self.hint_button = ttk.Button(buttons, text="힌트", command=lambda : app.get_hint(self))
        self.hint_button.pack(side=tk.LEFT, padx=6)

        self.check_button = ttk.Button(buttons, text="채점", command=lambda : app.check_current(self))
        self.check_button.pack(side=tk.LEFT, padx=6)

        ttk.Button(buttons, text="다음", command=lambda: app.next_word(self)).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(self, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(self, textvariable=self.score_var).pack()

        ttk.Label(self, textvariable=self.tip_var, font=("NanumGothic", 10)).pack()


        ttk.Button(self, text="단어장", command=lambda: app.show_frame(VocabularyNotePage)).place(
            relx=1, rely=0.05, anchor="ne"
        )


class InputModal(tk.Toplevel):
    def __init__(self, parent, word: Word | None = None):
        super().__init__(parent)

        self.title("단어 추가" if word is None else "단어 수정")
        self.geometry("420x280")
        self.result = None

        ttk.Label(self, text="단어:").pack(pady=(5, 0))
        self.term_entry = ttk.Entry(self)
        self.term_entry.pack(fill="x", padx=20)

        ttk.Label(self, text="뜻:").pack(pady=(5, 0))
        self.meaning_entry = ttk.Entry(self)
        self.meaning_entry.pack(fill="x", padx=20)

        ttk.Label(self, text="힌트:").pack(pady=(5, 0))
        self.hint_entry = ttk.Entry(self)
        self.hint_entry.pack(fill="x", padx=20)

        if word is not None:
            self.term_entry.insert(0, word.term)
            self.meaning_entry.insert(0, word.meaning)
            self.hint_entry.insert(0, word.hint)

        ttk.Button(self, text="저장", command=self.on_submit).pack(pady=10)

        ttk.Label(self, text="영어 단어가 같은 단어는 덮어쓰기됩니다.").pack(pady=5)

        self.transient(parent) 
        self.grab_set()
        parent.wait_window(self)

    def on_submit(self):
        term = self.term_entry.get()
        meaning = self.meaning_entry.get()
        if not term or not meaning:
            messagebox.showwarning("오류!", "단어와 뜻은 반드시 입력해야합니다")
            return
        
        self.result = {
            "term": term,
            "meaning": meaning,
            "hint": self.hint_entry.get()
        }
        self.destroy()

class VocabularyNotePage(tk.Frame):

    def __init__(self, parent, app: VocabularyQuizApp) -> None:
        super().__init__(parent)

        """
        단어장 기능
        - 단어 리스트 확인
        - 단어 추가
        - 단어 삭제
        - 단어 수정
        """
        # buttons = ttk.Frame(self)
        # buttons.pack(pady=6)
        # ttk.Button(buttons, text="다음", command=lambda: app.next_word(self)).pack(
        #     side=tk.LEFT, padx=6
        # )

        self.app = app

        ttk.Label(self, text="단어장").pack(pady=(16, 4))

        list_container = ttk.Frame(self)
        list_container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(list_container, bg="white", height=120)
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.canvas.yview)

        self.word_list_frame = ttk.Frame(self.canvas)
        self.word_list_frame.bind("<Configure>", lambda event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.canvas.create_window((0, 0), window=self.word_list_frame, anchor="nw")
        self.canvas.config(yscrollcommand=scrollbar.set)

        self.canvas.bind_all("<MouseWheel>", lambda event: self._on_mousewheel(event, self.canvas))
        self.canvas.bind_all("<Button-4>", lambda event: self._on_mousewheel(event, self.canvas))
        self.canvas.bind_all("<Button-5>", lambda event: self._on_mousewheel(event, self.canvas))

        scrollbar.pack(side=tk.RIGHT, fill="y")
        self.canvas.pack(side=tk.LEFT, fill="both", expand=True, padx=10)

        for word in app.words:
            self.addWordItem(word)

    
        ttk.Button(self, text="돌아가기", command=lambda: app.show_frame(MainPage)).place(
            relx=1, rely=0.05, anchor="ne", x=-6
        )

        ttk.Button(self, text="추가하기", command=lambda: self.addWord()).pack(
            side=tk.RIGHT, padx=6
        )

    def addWordItem(self, word: Word) -> None:
        item_frame = ttk.Frame(self.word_list_frame, padding=5, borderwidth=1, relief="solid")
        item_frame.pack(fill="x", pady=2, expand=True)
        ttk.Label(item_frame, text=f"{word.term}: {word.meaning}").pack(
            side=tk.LEFT, padx=6
        )

        ttk.Button(item_frame, text="수정", width=4, command=lambda: self.modifyWord(word)).pack(
            side=tk.RIGHT, padx=2
        )

        ttk.Button(item_frame, text="삭제", width=4,command=lambda: self.deleteWord(word)).pack(
            side=tk.RIGHT, padx=2
        )

    def addWord(self) -> None:
        dialog = InputModal(self)
        if dialog.result:
            self.app.appendWord(**dialog.result)
            self.reloadWordItem()

    def modifyWord(self, word: Word) -> None:
        dialog = InputModal(self, word)
        if dialog.result:
            self.app.modifyWord(previousTerm=word.term, **dialog.result)
            self.reloadWordItem()

    def deleteWord(self, word: Word) -> None:
        result = messagebox.askyesno("확인", f"{word.term} 단어를 삭제하시겠습니까?")

        if result:
            self.app.deleteWord(word.term)
            self.reloadWordItem()

    def clearWordItem(self) -> None:
        for widget in self.word_list_frame.winfo_children():
            widget.destroy()

        self.word_list_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def reloadWordItem(self) -> None:
        self.clearWordItem()

        for word in self.app.words:
            self.addWordItem(word)


    def _on_mousewheel(self, event, canvas) -> None:
        if event.num == 5:
            delta = -1
        elif event.num == 4:
            delta = 1
        else:
            delta = int(event.delta / 120)
        canvas.yview_scroll(int(-1 * delta), "units")



class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.hint_showed = False
        self.score = 0
        self.total = 0

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

        container = tk.Frame(root)
        container.pack(fill="both", expand=True)

        self.frames = {}
        for pageClass in (MainPage, VocabularyNotePage):
            frame = pageClass(container, self)
            frame.grid(row=0, column=0, sticky="nsew")
            self.frames[pageClass] = frame

        self.show_frame(MainPage)

        self.next_word(self.frames[MainPage])

    def show_frame(self, pageClass):
        self.frames[pageClass].tkraise()
    
    def next_word(self, frame: MainPage) -> None:

        if(not self.words):
            frame.word_var.set("이런! 단어가 없습니다")
            frame.answer_entry.delete(0, tk.END)
            frame.answer_entry.insert(0, "단어장에서 단어를 추가하세요!")
            return

        self.current = draw_word(self.words, self.rng)

        self.checked = False
        self.hint_showed = False

        frame.word_var.set(self.current.term)
        frame.tip_var.set("Enter: 채점하기, shift Enter: 힌트보기")
        frame.answer_entry.delete(0, tk.END)
        frame.feedback_var.set("")

        frame.check_button.state(["!disabled"])
        frame.hint_button.state(["!disabled"])
        frame.answer_entry.focus()

    def check_current(self, frame: MainPage) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = frame.answer_entry.get()
        if check_answer(self.current, user_input):
            a = 0.5 if self.hint_showed else 1
            self.score += a
            frame.feedback_var.set(f"정답입니다! 점수 +{a}점!")
        else:
            frame.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        frame.score_var.set(f"Score: {self.score}/{self.total}")
        frame.check_button.state(["disabled"])
        frame.hint_button.state(["disabled"])

        frame.tip_var.set("Enter: 다음 문제")

    def onEnterKeyPressed(self, frame: MainPage) -> None:
        if self.current is None:
            return
        
        if self.checked:
            self.next_word(frame)
        else:
            self.check_current(frame)

    def get_hint(self, frame: MainPage) -> None:
        if self.current is None or self.checked or self.hint_showed:
            return
        
        self.hint_showed = True
        
        frame.feedback_var.set(f"힌트: {self.current.hint}")
        frame.hint_button.state(["disabled"])

        frame.tip_var.set("Enter: 채점하기")

    def appendWord(self, term: str, meaning: str, hint: str) -> None:

        self.words = [word for word in self.words if word.term != term]
        self.words.append(Word(term, meaning, hint))

    def modifyWord(self, previousTerm: str, term: str, meaning: str, hint: str) -> None:
        self.words = [word for word in self.words if word.term != previousTerm]
        self.words.append(Word(term, meaning, hint))

    def deleteWord(self, term: str) -> None:
        self.words = [word for word in self.words if word.term != term]