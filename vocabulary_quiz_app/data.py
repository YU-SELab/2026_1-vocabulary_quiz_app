#words.txt 파일에서 단어를 불러오는 함수와 단어 추가 기능을 위한 Word 클래스 임포트
from vocabulary_quiz_app.quiz_logic import Word

from pathlib import Path

WORDS_FILE = Path(__file__).parent.parent / "words.txt"

def load_words() -> list[Word]:
    words = []

    try:
        with open(WORDS_FILE, encoding="utf-8") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                term, meaning = line.split(",", 1)

                words.append(
                    Word(term=term, meaning=meaning)
                )

    except FileNotFoundError:
        pass

    return words

WORDS = load_words()