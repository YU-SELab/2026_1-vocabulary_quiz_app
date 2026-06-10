from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORDS


def main() -> int:
    root = tk.Tk()
    
    messagebox.showinfo(
        "환영합니다!", 
        "단어 퀴즈 앱에 오신 것을 환영합니다!\n오늘도 파이팅해서 만점을 노려보세요! 🔥"
    )
    
    VocabularyQuizApp(root, WORDS)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()