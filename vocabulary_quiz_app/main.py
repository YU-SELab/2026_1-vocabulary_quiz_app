from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORDS


def main() -> int:
    # 사용자 입력으로 난이도 선택
    difficulty = input("난이도를 선택하세요 (easy, medium, hard): ").strip()
    root = tk.Tk()
    VocabularyQuizApp(root, WORDS, difficulty=difficulty)  # 난이도 전달
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
