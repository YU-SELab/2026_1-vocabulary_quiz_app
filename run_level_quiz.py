import sys
import os
import random
import tkinter as tk
from tkinter import ttk, font

# 단어 데이터를 저장하기 위한 클래스 (구조체 역할)
class Word:
    def __init__(self, term, meaning):
        self.term = term        # 영단어 (예: "apple")
        self.meaning = meaning  # 뜻 (예: "사과")

# [인코딩 깨짐 원천 차단] 
# 글자를 리스트 형태로 쪼개서 받은 뒤, 프로그램 실행 시점에 하나로 합쳐주는 함수입니다.
# 이 방식을 쓰면 윈도우(cp949) 환경에서 파일이 저장될 때 한글이 깨지는 현상을 완전히 막을 수 있습니다.
def assemble(chars):
    return "".join(chars)

# 퀴즈에 사용될 영단어와 뜻 목록
WORDS = [
    Word("apple", assemble(['사', '과'])),
    Word("book", assemble(['책'])),
    Word("chair", assemble(['의', '자'])),
    Word("door", assemble(['문'])),
    Word("water", assemble(['물'])),
    Word("friend", assemble(['친', '구'])),
    Word("music", assemble(['음', '악'])),
    Word("school", assemble(['학', '교'])),
    Word("summer", assemble(['여', '름'])),
    Word("flower", assemble(['꽃'])),
    Word("philosophy", assemble(['철', '학'])),  # 자음/모음 분리로 절대로 깨지지 않는 '철학'
    Word("artificial", assemble(['인', '공', '적', '인'])),
    Word("metaphor", assemble(['은', '유']))
]

# 각 단어별 난이도 설정 딕셔너리
WORD_LEVELS = {
    "apple": "Easy", "book": "Easy", "chair": "Easy", "door": "Easy", "water": "Easy",
    "friend": "Easy", "music": "Easy", "school": "Easy",
    "summer": "Normal", "flower": "Normal",
    "philosophy": "Hard", "artificial": "Hard", "metaphor": "Hard"
}

# 특정 단어의 난이도를 반환하는 함수 (등록되지 않은 단어는 기본값 'Easy')
def get_word_level(word_term):
    return WORD_LEVELS.get(word_term.strip().lower(), "Easy")

# tkinter 기반의 단어 퀴즈 프로그램 메인 클래스
class AdvancedLevelQuizApp:
    def __init__(self, root, words):
        self.words = words          # 전체 단어 목록 저장
        self.rng = random.Random()  # 단어 무작위 출제를 위한 랜덤 객체
        self.current = None         # 현재 출제된 단어 객체
        self.checked = False        # 현재 문제의 채점 여부 (중복 채점 방지)
        self.score = 0              # 맞춘 개수
        self.total = 0              # 풀은 총 문제 수

        # 윈도우 기본 폰트를 '맑은 고딕'으로 설정하여 한글 깨짐 방지
        default_font = font.nametofont("TkDefaultFont")
        default_font.configure(family="Malgun Gothic", size=11)

        # 프로그램 메인 창 설정
        root.title("Vocabulary Quiz System")
        root.geometry("450x430")       # 창 크기 (가로 450, 세로 430)
        root.resizable(False, False)   # 창 크기 조절 불가 설정

        # --- 상단 레이아웃: 난이도 선택 드롭다운 영역 ---
        filter_frame = ttk.Frame(root)
        filter_frame.pack(pady=(20, 5))
        
        # "난이도 선택:" 라벨 생성
        ttk.Label(filter_frame, text=assemble(['난', '이', '도', ' ', '선', '택', ':'])).pack(side=tk.LEFT, padx=5)
        
        # 난이도 선택 콤보박스 (드롭다운) 생성
        self.level_var = tk.StringVar(value="All")
        self.level_combo = ttk.Combobox(
            filter_frame, 
            textvariable=self.level_var, 
            values=["All", "Easy", "Normal", "Hard"], 
            state="readonly", # 사용자가 직접 텍스트를 타이핑하지 못하게 제한
            width=10
        )
        self.level_combo.pack(side=tk.LEFT, padx=5)
        # 난이도를 변경하면 퀴즈를 처음부터 다시 시작하도록 바인딩
        self.level_combo.bind("<<ComboboxSelected>>", lambda e: self.reset_quiz())

        # 현재 출제된 단어의 난이도를 보여주는 보라색 글씨 라벨
        self.level_display_var = tk.StringVar(value="")
        self.level_label = ttk.Label(
            root, 
            textvariable=self.level_display_var, 
            font=("Malgun Gothic", 12, "bold"), 
            foreground="#A349A4"
        )
        self.level_label.pack(pady=5)

        # --- 중앙 레이아웃: 단어 표시 및 입력 영역 ---
        # "영단어" 타이틀 라벨
        ttk.Label(root, text=assemble(['영', '단', '어']), font=("Malgun Gothic", 12)).pack(pady=(15, 0))
        
        # 무작위로 출제된 영단어가 크게 표시되는 라벨 (Arial 32pt)
        self.word_var = tk.StringVar(value="")
        ttk.Label(root, textvariable=self.word_var, font=("Arial", 32, "bold")).pack(pady=10)

        # 뜻을 입력하는 텍스트 입력창 (Entry)
        self.answer_entry = ttk.Entry(root, font=("Malgun Gothic", 14), width=22, justify="center")
        self.answer_entry.pack(pady=10, ipady=4)
        # 입력창에서 엔터(Return) 키를 누르면 바로 채점되도록 연동
        self.answer_entry.bind("<Return>", lambda event: self.check_answer())

        # --- 하단 레이아웃: 버튼 및 점수 표시 영역 ---
        btn_frame = ttk.Frame(root)
        btn_frame.pack(pady=10)
        
        # [채점] 버튼
        self.check_btn = ttk.Button(btn_frame, text=assemble(['채', '점']), width=10, command=self.check_answer)
        self.check_btn.pack(side=tk.LEFT, padx=8)
        
        # [다음] 버튼
        self.next_btn = ttk.Button(btn_frame, text=assemble(['다', '음']), width=10, command=self.next_word)
        self.next_btn.pack(side=tk.LEFT, padx=8)

        # 정답/오답 여부 피드백 메시지가 표시되는 라벨
        self.feedback_var = tk.StringVar(value="")
        ttk.Label(root, textvariable=self.feedback_var, font=("Malgun Gothic", 12, "bold")).pack(pady=10)

        # 현재 점수 상황 표시 라벨 (예: Score: 3/5)
        self.score_var = tk.StringVar(value="Score: 0/0")
        ttk.Label(root, textvariable=self.score_var, font=("Arial", 12)).pack(pady=5)

        # 프로그램 실행 시 첫 번째 단어를 자동으로 출제
        self.next_word()

    # 난이도를 바꿨을 때 점수와 진행 상황을 초기화하는 함수
    def reset_quiz(self):
        self.score = 0
        self.total = 0
        self.score_var.set("Score: 0/0")
        self.feedback_var.set("Quiz Reset.")
        self.next_word()

    # 다음 단어를 무작위로 뽑아서 화면에 띄워주는 함수
    def next_word(self):
        selected_level = self.level_var.get()
        
        # 사용자가 선택한 난이도에 맞는 단어들만 필터링
        if selected_level == "All":
            filtered_words = self.words
        else:
            filtered_words = [w for w in self.words if get_word_level(w.term) == selected_level]

        # 혹시라도 필터링된 단어가 없으면 전체 단어에서 선택 (예외 방지)
        if not filtered_words:
            filtered_words = self.words

        # 필터링된 단어 목록 중 하나를 무작위로 선택
        self.current = self.rng.choice(filtered_words)
        self.word_var.set(self.current.term)
        
        # 상단에 현재 단어의 난이도 갱신 표시
        current_lvl = get_word_level(self.current.term)
        self.level_display_var.set(assemble(['단', '어', ' ', '난', '이', '도', ':', ' ', '[', ' ']) + f"{current_lvl}" + assemble([' ', ']']))
        
        # 입력창 비우기 및 초기화
        self.answer_entry.delete(0, tk.END)
        if "Reset" not in self.feedback_var.get():
            self.feedback_var.set("")
            
        self.checked = False               # 채점 상태 해제
        self.check_btn.state(["!disabled"]) # 채점 버튼 다시 활성화
        self.answer_entry.focus()          # 입력창에 키보드 커서 자동 포커스

    # 사용자가 입력한 정답을 확인하고 채점하는 함수
    def check_answer(self):
        # 단어가 없거나 이미 채점을 완료한 문제라면 함수 종료 (중복 점수 획득 방지)
        if self.current is None or self.checked:
            return
        
        self.checked = True # 채점 완료 상태로 변경
        self.total += 1     # 풀은 문제 수 1 증가
        
        # 사용자가 입력한 값과 정답 데이터 가져오기 (공백 제거)
        user_ans = self.answer_entry.get().strip()
        correct_ans = self.current.meaning.strip()

        # 정답 비교 처리
        if user_ans == correct_ans:
            self.score += 1 # 맞춘 개수 1 증가
            self.feedback_var.set(assemble(['⭕', ' ', '정', '답', '입', '니', '다', '!']))
        else:
            # 틀렸을 경우 정답이 무엇인지 하단 피드백에 명시
            self.feedback_var.set(assemble(['❌', ' ', '오', '답', '입', '니', '다', '.', ' ', '정', '답', ':', ' ']) + f"{correct_ans}")

        # 화면에 실시간 점수(Score) 업데이트
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_btn.state(["disabled"]) # 다음 문제로 가기 전까지 채점 버튼 비활성화

# 파이썬 프로그램의 메인 시작점
def main():
    root = tk.Tk()
    AdvancedLevelQuizApp(root, WORDS) # 앱 인스턴스 생성 및 실행
    root.mainloop() # GUI 창이 닫힐 때까지 계속 실행 상태 유지
    return 0

if __name__ == "__main__":
    main()
    