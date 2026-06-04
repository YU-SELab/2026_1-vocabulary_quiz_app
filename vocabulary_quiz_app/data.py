from __future__ import annotations

import json
import os
from vocabulary_quiz_app.quiz_logic import Word

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE_PATH = os.path.join(BASE_DIR, "words.json")

def load_words() -> list[Word]:
    try:
        with open(JSON_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            # JSON 배열 안에 딕셔너리를 Word 데이터 클래스 인스턴스로 변환
            return [Word(term=item["term"], meaning=item["meaning"]) for item in data]
            
    except FileNotFoundError:
        print(f"경고: {JSON_FILE_PATH} 파일을 찾을 수 없습니다. 빈 단어장으로 시작합니다.")
        return []
    except json.JSONDecodeError:
        print("경고: JSON 파일의 형식이 올바르지 않습니다. 쉼표나 괄호를 확인해주세요.")
        return []

# WORDS 리스트를 함수 실행 결과로 초기화
WORDS: list[Word] = load_words()
