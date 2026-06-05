from __future__ import annotations

import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORDS


def main() -> int:
    print("\n🚀 [환영합니다] 단어 퀴즈 앱 시스템이 정상적으로 시작되었습니다.") # 프로그램 시작할 때 환영메시지 출력
    root = tk.Tk()
    VocabularyQuizApp(root, WORDS)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
