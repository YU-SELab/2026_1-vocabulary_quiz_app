from __future__ import annotations

import tkinter as tk

from app import VocabularyQuizApp
from data import WORDS


def main() -> int:
    root = tk.Tk()
    VocabularyQuizApp(root, WORDS)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
