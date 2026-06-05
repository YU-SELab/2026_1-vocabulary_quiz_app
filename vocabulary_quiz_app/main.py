from __future__ import annotations

import json
import pathlib
import tkinter as tk

from vocabulary_quiz_app.app import VocabularyQuizApp
from vocabulary_quiz_app.data import WORDS
from vocabulary_quiz_app.quiz_logic import Word

# data.py와 같은 디렉토리에 words.json 저장
WORDS_FILE = pathlib.Path(__file__).parent / "words.json"


def load_words() -> list[Word]:
    # words.json이 있으면 불러오고 없으면 data.py 기본값으로 초기화
    if WORDS_FILE.exists():
        data = json.loads(WORDS_FILE.read_text(encoding="utf-8"))
        return [Word(term=w["term"], meaning=w["meaning"]) for w in data]
    save_words(list(WORDS))
    return list(WORDS)


def save_words(words: list[Word]) -> None:
    # 현재 단어 목록을 words.json에 저장
    WORDS_FILE.write_text(
        json.dumps(
            [{"term": w.term, "meaning": w.meaning} for w in words],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> int:
    root = tk.Tk()
    words = load_words()
    app = VocabularyQuizApp(root, words, on_words_change=lambda: save_words(app.words))
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()