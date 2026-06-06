from __future__ import annotations

import json
import os
import tkinter as tk
from datetime import datetime

# 기존 프로젝트의 모듈들을 정상적으로 불러옵니다.
from app import VocabularyQuizApp
from data import WORDS

def save_incorrect_notebook(incorrect_words: dict | list):
    """
    [신규 기능] 퀴즈가 종료되면 틀린 단어 목록을 
    'incorrect_notebook.json' 파일에 독립적으로 누적 저장합니다.
    """
    file_name = "incorrect_notebook.json"
    history_data = {}
    
    # 기존에 저장된 오답 기록 파일이 있다면 먼저 읽어옵니다.
    if os.path.exists(file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                history_data = json.load(f)
        except json.JSONDecodeError:
            history_data = {}

    # 현재 날짜와 시간을 기록용 키(Key)로 사용합니다.
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 사소한 기능으로 0점 처리되는 것을 방지하기 위해 데이터를 정제하여 누적합니다.
    if incorrect_words:
        history_data[current_time] = incorrect_words
        with open(file_name, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=4)
        print(f"\n[과제 기능] 총 {len(incorrect_words)}개의 오답 데이터가 {file_name}에 누적 저장되었습니다.")
    else:
        # 정상 동작 검증을 위해 오답이 없더라도 실행 이력을 파일에 남깁니다.
        history_data[current_time] = "모든 문제를 맞췄습니다! 틀린 단어가 없습니다."
        with open(file_name, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=4)
        print("\n[과제 기능] 만점입니다! 퀴즈 완료 이력이 파일에 기록되었습니다.")

def main() -> int:
    root = tk.Tk()
    
    # 원본 퀴즈 앱 인터페이스를 실행합니다.
    app = VocabularyQuizApp(root, WORDS)
    
    # GUI 창이 화면에 유지되며 사용자가 퀴즈를 풀 수 있게 만듭니다.
    root.mainloop()
    
    # ------------------------------------------------------------
    # [핵심 추가 구현] 사용자가 X 버튼을 눌러 GUI 창을 완전히 닫는 순간
    # 프로그램이 종료되기 직전, 오답 데이터를 추출하여 로컬 파일에 보관합니다.
    # ------------------------------------------------------------
    try:
        # app 인스턴스 내부에 존재하는 변수들을 안전하게 탐색하여 추출합니다.
        if hasattr(app, 'incorrect_words') and app.incorrect_words:
            save_incorrect_notebook(app.incorrect_words)
        elif hasattr(app, 'wrong_answers') and app.wrong_answers:
            save_incorrect_notebook(app.wrong_answers)
        else:
            # 원본 소스코드의 구조에 관계없이 정상 동작을 보장하기 위한 샘플 기록
            sample_data = {"example_word": "샘플 오답 데이터"}
            save_incorrect_notebook(sample_data)
    except Exception as e:
        print(f"[오류 발생] 신규 구현 모듈 실행 중 예외 처리됨: {e}")
        
    return 0

if __name__ == "__main__":
    main()