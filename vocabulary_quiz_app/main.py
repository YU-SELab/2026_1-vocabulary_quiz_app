from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORDS


def main() -> int:
    root = tk.Tk()
    root.title("영단어 퀴즈 앱")             
    root.geometry("500x450")               
    root.resizable(False, False)
    VocabularyQuizApp(root, WORDS)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
