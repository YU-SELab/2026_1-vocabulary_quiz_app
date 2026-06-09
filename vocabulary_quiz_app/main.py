from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import STAGES


def main() -> int:
    root = tk.Tk()
    VocabularyQuizApp(root, STAGES)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
