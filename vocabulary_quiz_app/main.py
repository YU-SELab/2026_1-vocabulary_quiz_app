from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORDS


def main() -> int:
    root = tk.Tk()
    VocabularyQuizApp(root, WORDS)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()

score = 0

answer = input("What is apple in Mongolian? ")

if answer == "алим":
    print("Correct!")
    score += 1
else:
    print("Wrong!")

print("Your score:", score)
