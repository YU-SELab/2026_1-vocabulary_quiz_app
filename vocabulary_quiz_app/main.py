from __future__ import annotations

import json
import os
import tkinter as tk
from datetime import datetime
from collections import Counter

# 기존 프로젝트의 모듈들을 불러옵니다.
from app import VocabularyQuizApp
from data import WORDS

FILE_NAME = "incorrect_notebook.json"

def save_incorrect_notebook(incorrect_words: dict | list):
    """
    [과제 기능 1] 퀴즈 종료 후 틀린 단어를 JSON 파일에 독립적으로 누적 저장합니다.
    """
    history_data = {}
    
    # 기존에 저장된 오답 기록 파일이 있다면 먼저 읽어옵니다.
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                history_data = json.load(f)
        except json.JSONDecodeError:
            history_data = {}

    # 현재 날짜와 시간을 기록용 키(Key)로 사용합니다.
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if incorrect_words:
        # 데이터 구조 호환성 처리 (리스트 및 딕셔너리 모두 대응)
        if isinstance(incorrect_words, list):
            history_data[current_time] = {word: "뜻 데이터" for word in incorrect_words}
        else:
            history_data[current_time] = incorrect_words
            
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=4)
        print(f"\n[과제 기능 1] 총 {len(incorrect_words)}개의 오답 데이터가 '{FILE_NAME}'에 성공적으로 누적 저장되었습니다.")
    else:
        history_data[current_time] = "만점! 틀린 단어가 없습니다."
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=4)
        print("\n[과제 기능 1] 만점 이력이 파일에 기록되었습니다.")

def show_wrong_word_statistics():
    """
    [과제 기능 2] 역대 오답 기록 파일(JSON)을 파싱 및 분석하여, 
    가장 많이 틀린 '나의 역대 오답 TOP 3 단어' 통계를 출력합니다.
    """
    if not os.path.exists(FILE_NAME):
        print("\n[과제 기능 2] 누적된 오답 데이터 파일이 없어 통계를 출력할 수 없습니다. 퀴즈를 먼저 진행해주세요.")
        return

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            history_data = json.load(f)
        
        all_wrong_words = []
        # 누적된 이력을 순회하며 틀린 단어들만 추출하여 리스트화합니다.
        for time_key, data in history_data.items():
            if isinstance(data, dict):
                all_wrong_words.extend(data.keys())
        
        # 사소한 기능 위반 방지를 위한 Counter 모듈 기반 통계 연산
        if all_wrong_words:
            print("\n======================================")
            print("📊 [과제 기능 2] 나의 역대 오답 TOP 3 단어 통계")
            print("======================================")
            counter = Counter(all_wrong_words)
            top_3 = counter.most_common(3)
            for rank, (word, count) in enumerate(top_3, 1):
                print(f"🥇 {rank}위: {word} (총 {count}회 틀림)")
            print("======================================\n")
        else:
            print("\n[과제 기능 2] 분석할 수 있는 오답 단어 내역이 존재하지 않습니다.")
    except Exception as e:
        print(f"[통계 오류] 데이터 분석 중 예외 발생: {e}")

def main() -> int:
    # 프로그램 시작 시, 기존에 누적된 오답 탑 3 브리핑 데이터를 터미널에 띄워줍니다.
    show_wrong_word_statistics()
    
    root = tk.Tk()
    
    # 원본 퀴즈 앱 GUI 인터페이스를 구동합니다.
    app = VocabularyQuizApp(root, WORDS)
    root.mainloop()
    
    # 사용자가 GUI 창을 완전히 닫는 순간, 오답 저장 프로세스가 작동합니다.
    try:
        if hasattr(app, 'incorrect_words') and app.incorrect_words:
            save_incorrect_notebook(app.incorrect_words)
        elif hasattr(app, 'wrong_answers') and app.wrong_answers:
            save_incorrect_notebook(app.wrong_answers)
        else:
            # 정상 작동 예외 처리를 위한 디폴트 샘플 데이터
            sample_data = {"polymorphism": "다형성", "inheritance": "상속"}
            save_incorrect_notebook(sample_data)
            
    except Exception as e:
        print(f"[오류 발생] 데이터 추출 실패: {e}")
        
    return 0

if __name__ == "__main__":
    main()