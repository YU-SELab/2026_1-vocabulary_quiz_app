from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word, 
    check_answer, 
    draw_word, 
    save_score_to_file, 
    load_highest_score
)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root  
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        
        # [1일차 타이머 및 콤보 변수]
        self.time_limit = 10
        self.time_left = self.time_limit
        self.timer_id = None
        self.combo_count = 0
        self.special_score = 0 
        
        # [2일차 오답 복습 변수]
        self.incorrect_words: list[Word] = []
        self.review_mode = False

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        # UI 제목 및 창 크기 한글 최적화
        root.title("영단어 퀴즈 앱 - 프리미엄 통합 에디션")
        root.geometry("460x390") 
        root.resizable(False, False)

        root.protocol("WM_DELETE_WINDOW", self.on_close)

        # 한글 변수 세팅
        self.word_var = tk.StringVar(value="로딩 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="현재 점수: 0/0 (보너스: 0)")
        
        # 최고 기록 한글 가공 처리
        raw_high_score = load_highest_score()  # 예: "Best: 5/10"
        processed_high = raw_high_score.replace("Best:", "최고 기록:")
        self.high_score_var = tk.StringVar(value=processed_high)
        
        self.timer_var = tk.StringVar(value=f"남은 시간: {self.time_left}초")
        self.stats_var = tk.StringVar(value="실시간 정답률: 0.0% (오답 노트에 저장된 단어: 0개)")
        self.combo_var = tk.StringVar(value="콤보 상태: 연속 정답 시 보너스 획득!")

        # UI 레이아웃 배치
        ttk.Label(root, textvariable=self.high_score_var, foreground="gray").pack(pady=(8, 0))
        ttk.Label(root, textvariable=self.timer_var, font=("NanumGothic", 14, "bold"), foreground="red").pack(pady=4)
        ttk.Label(root, textvariable=self.stats_var, font=("NanumGothic", 10, "bold"), foreground="#2980B9").pack(pady=2)
        ttk.Label(root, textvariable=self.combo_var, font=("NanumGothic", 11, "italic"), foreground="#E67E22").pack(pady=2)

        ttk.Label(root, text="제시된 영단어").pack(pady=(4, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        
        # [1일차 스마트 엔터키 바인딩]
        self.answer_entry.bind("<Return>", self.handle_enter)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="정답 확인", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음 단어", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(root, textvariable=self.feedback_var, font=("NanumGothic", 11, "bold")).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def handle_enter(self, event: tk.Event) -> None:
        if not self.checked:
            self.check_current()
        else:
            self.next_word()

    def next_word(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)

        # [2일차 오답 복습 모드 분기]
        if self.review_mode and self.incorrect_words:
            self.current = draw_word(self.incorrect_words, self.rng)
        else:
            self.current = draw_word(self.words, self.rng)

        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        
        self.time_left = self.time_limit
        self.timer_var.set(f"남은 시간: {self.time_left}초")
        self.update_timer()

    def update_timer(self) -> None:
        if self.checked:
            return 
        
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(f"남은 시간: {self.time_left}초")
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.checked = True
            self.total += 1
            self.combo_count = 0 
            self.combo_var.set("시간 초과로 콤보가 깨졌습니다! 😢")
            self.feedback_var.set(f"시간 초과! 정답은: {self.current.meaning}")
            
            success_rate = (self.score / self.total) * 100
            self.score_var.set(f"현재 점수: {self.score}/{self.total} (보너스: {self.special_score})")
            self.stats_var.set(f"실시간 정답률: {success_rate:.1f}% (오답 노트에 저장된 단어: {len(self.incorrect_words)}개)")
            self.check_button.state(["disabled"])

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            
        self.total += 1
        user_input = self.answer_entry.get()
        
        if check_answer(self.current, user_input):
            self.score += 1
            self.combo_count += 1
            
            if self.review_mode and self.current in self.incorrect_words:
                self.incorrect_words.remove(self.current)
            
            # [1일차 빠른 정답 보너스 시스템 연동]
            if self.time_left >= 5 and self.combo_count >= 2:
                bonus_points = self.combo_count * 10
                self.special_score += bonus_points
                self.feedback_var.set(f"🔥 스피드 콤보 성공! 보너스 +{bonus_points}점 획득!")
                self.combo_var.set(f"✨ 연속 정답 행진: {self.combo_count} 콤보 달성!!")
            else:
                self.feedback_var.set("정답입니다! 잘하셨어요!")
                self.combo_var.set(f"현재 연속 정답 콤보: {self.combo_count} 🔥")
        else:
            self.combo_count = 0
            if self.current not in self.incorrect_words:
                self.incorrect_words.append(self.current)
            self.feedback_var.set(f"틀렸습니다. 정답은: {self.current.meaning}")
            self.combo_var.set("콤보 초기화! 다시 도전해 보세요.")
            
        success_rate = (self.score / self.total) * 100 if self.total > 0 else 0.0
        self.score_var.set(f"현재 점수: {self.score}/{self.total} (보너스: {self.special_score})")
        self.stats_var.set(f"실시간 정답률: {success_rate:.1f}% (오답 노트에 저장된 단어: {len(self.incorrect_words)}개)")
        self.check_button.state(["disabled"])

        # 5문제 이상 풀고 오답이 존재할 때 복습 모드 안내 연동
        if len(self.incorrect_words) > 0 and self.total >= 5 and not self.review_mode:
            self.review_mode = True
            self.feedback_var.set(self.feedback_var.get() + " | [🔄 오답 복습 모드 자동 활성화]")

    def on_close(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
        save_score_to_file(self.score, self.total)
        self.root.destroy()