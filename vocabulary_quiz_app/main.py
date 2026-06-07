from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import Easy_Words,Medium_Words,Hard_Words


def main() -> int:
    root = tk.Tk()
    root.title("난이도 선택")
    root.geometry("400x300")
    root.resizable(False,False)
    
    selected_words: list=[]
    def select_level(level_name: str)-> None:
        nonlocal selected_words
        if level_name == "쉬움":
            selected_words=list(Easy_Words)
        elif level_name == "중간":
            selected_words=list(Medium_Words)
        elif level_name == "어려움":
            selected_words=list(Hard_Words)
        root.destroy()
    ttk.Label(root, text="단어퀴즈 난이도 선택", font=("NanumGothic",14,"bold")).pack(pady=20)
    ttk.Button(root, text="쉬움 (Easy)", command=lambda: select_level("쉬움")).pack(pady=6, ipadx=20)
    ttk.Button(root, text="중간 (Medium)", command=lambda: select_level("중간")).pack(pady=6, ipadx=20)
    ttk.Button(root, text="어려움 (Hard)", command=lambda: select_level("어려움")).pack(pady=6, ipadx=20)
    root.mainloop()
    
    if selected_words:
        quiz_root=tk.Tk()
        VocabularyQuizApp(quiz_root, selected_words)
        quiz_root.mainloop()
    return 0


if __name__ == "__main__":
    main()
