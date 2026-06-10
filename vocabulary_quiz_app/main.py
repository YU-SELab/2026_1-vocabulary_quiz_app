from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp


def main() -> int:
    root = tk.Tk()
    VocabularyQuizApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
