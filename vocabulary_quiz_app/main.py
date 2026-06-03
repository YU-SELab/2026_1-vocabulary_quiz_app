from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORD_CATEGORIES


def main() -> int:
    root = tk.Tk()
    VocabularyQuizApp(root, WORD_CATEGORIES)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
