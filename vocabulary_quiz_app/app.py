from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import (
    Word,
    check_answer,
    draw_word,
    format_seconds,
    MistakeTracker,
    score_with_time_bonus,
)

TIME_LIMIT = 10  # 한 문제에 주는 제한시간(초)


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        self.tracker = MistakeTracker()  # 망각 곡선 기반 복습 예약 추적기
        self.review_mode = False  # 지금 복습 모드인지 여부

        self.seconds_left = TIME_LIMIT  # 지금 문제의 남은 시간
        self.timer_job: str | None = None  # 예약된 카운트다운 작업 id (취소용)

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("560x430")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="점수: 0점 (0문제)")
        self.mode_var = tk.StringVar(value="모드: 일반")
        self.review_var = tk.StringVar(value="복습 예약: 없음")
        self.timer_var = tk.StringVar(value=f"남은 시간: {TIME_LIMIT}초")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()
        ttk.Label(root, textvariable=self.timer_var, font=("NanumGothic", 13)).pack(pady=(6, 0))
        ttk.Label(root, textvariable=self.mode_var).pack(pady=(4, 0))

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", lambda _event: self.check_current())

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        self.review_button = ttk.Button(
            buttons, text="복습 모드", command=self.toggle_review
        )
        self.review_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()
        ttk.Label(
            root,
            textvariable=self.review_var,
            wraplength=520,
            justify="center",
        ).pack(pady=(4, 0))

        self.next_word()

    def next_word(self) -> None:
        self.cancel_timer()  # 이전 문제 타이머가 남아 있으면 끈다

        if self.review_mode:
            # 복습 모드에서는 '복습 예정 시간이 된 단어'만 출제한다.
            if self.tracker.due_size() == 0:
                self.review_mode = False
                self.review_button.config(text="복습 모드")
                self.mode_var.set("모드: 일반")
                wait_text = self.next_due_text()
                self.feedback_var.set(f"아직 복습 시간이 된 단어가 없어요. {wait_text}")
                self.current = draw_word(self.words, self.rng)
            else:
                self.current = self.tracker.pick_due(self.rng)
        else:
            self.current = draw_word(self.words, self.rng)

        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        if not self.feedback_var.get().startswith("아직 복습 시간이"):
            self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()
        self.update_review_status()

        # 타이머 다시 시작
        self.seconds_left = TIME_LIMIT
        self.timer_var.set(f"남은 시간: {self.seconds_left}초")
        self.tick()

    def tick(self) -> None:
        # 1초마다 자기 자신을 다시 예약하는 카운트다운
        if self.checked:
            return
        if self.seconds_left <= 0:
            self.time_over()
            return
        self.timer_var.set(f"남은 시간: {self.seconds_left}초")
        self.seconds_left -= 1
        self.timer_job = self.root.after(1000, self.tick)  # 1초 뒤 다시 tick

    def cancel_timer(self) -> None:
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def time_over(self) -> None:
        # 시간이 다 되면 자동 오답 처리 (= 틀린 것과 같게 취급)
        if self.checked or self.current is None:
            return
        self.checked = True
        self.timer_job = None
        self.total += 1
        self.timer_var.set("시간 초과!")
        interval = self.tracker.mark_wrong(self.current)
        self.feedback_var.set(
            f"시간 초과! 정답: {self.current.meaning} · "
            f"{format_seconds(interval)} 뒤 복습 예약"
        )
        self.finish_question()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.cancel_timer()  # 채점했으니 타이머 정지
        self.total += 1

        correct = check_answer(self.current, self.answer_entry.get())
        gained = score_with_time_bonus(correct, self.seconds_left)
        self.score += gained

        if correct:
            if self.review_mode:
                interval = self.tracker.mark_correct(self.current)
                if interval == 0:
                    self.feedback_var.set(f"정답! +{gained}점 · 이 단어 복습 완료 🎉")
                elif interval is None:
                    self.feedback_var.set(f"정답! +{gained}점")
                else:
                    streak = self.tracker.correct_streak_of(self.current)
                    self.feedback_var.set(
                        f"정답! +{gained}점 · 숙련 {streak}/{self.tracker.MASTER_STREAK} · "
                        f"다음 복습은 {format_seconds(interval)} 뒤"
                    )
            else:
                self.feedback_var.set(
                    f"정답! +{gained}점 (시간보너스 {self.seconds_left}초)"
                )
        else:
            interval = self.tracker.mark_wrong(self.current)
            self.feedback_var.set(
                f"오답입니다. 정답: {self.current.meaning} · "
                f"{format_seconds(interval)} 뒤 복습 예약"
            )

        self.finish_question()

    def finish_question(self) -> None:
        # 채점/시간초과 뒤에 공통으로 하는 마무리
        self.score_var.set(f"점수: {self.score}점 ({self.total}문제)")
        self.update_review_status()
        self.check_button.state(["disabled"])

        # 복습 중에 지금 당장 풀 수 있는 예약 단어가 다 없어지면 일반 모드로 자동 복귀
        if self.review_mode and self.tracker.due_size() == 0:
            self.review_mode = False
            self.review_button.config(text="복습 모드")
            self.mode_var.set("모드: 일반")
            current_feedback = self.feedback_var.get()
            self.feedback_var.set(
                f"{current_feedback} · 지금 복습할 단어가 없어 일반 모드로 돌아갑니다."
            )

    def toggle_review(self) -> None:
        # 켜려는데 복습할 단어가 아예 없으면 안내만 하고 끝낸다.
        if not self.review_mode:
            if self.tracker.size() == 0:
                self.feedback_var.set("아직 틀린 단어가 없어요.")
                return
            if self.tracker.due_size() == 0:
                self.feedback_var.set(f"아직 복습 시간이 된 단어가 없어요. {self.next_due_text()}")
                self.update_review_status()
                return

        self.review_mode = not self.review_mode
        self.review_button.config(
            text="일반 모드" if self.review_mode else "복습 모드"
        )
        self.mode_var.set("모드: 망각 곡선 복습" if self.review_mode else "모드: 일반")
        self.next_word()

    def next_due_text(self) -> str:
        seconds = self.tracker.next_due_in_seconds()
        if seconds is None:
            return "복습 예약이 없습니다."
        if seconds == 0:
            return "지금 복습할 수 있습니다."
        return f"다음 복습까지 {format_seconds(seconds)} 남았습니다."

    def update_review_status(self) -> None:
        due_count = self.tracker.due_size()
        total_count = self.tracker.size()
        pending_count = self.tracker.pending_size()
        self.review_var.set(
            f"복습 예약: 전체 {total_count}개 / 지금 가능 {due_count}개 / 대기 {pending_count}개\n"
            f"{self.tracker.summary()}"
        )
