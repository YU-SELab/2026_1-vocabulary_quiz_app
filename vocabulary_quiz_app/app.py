from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word

TOTAL_TIME = 60
RUNNER_FRAMES = ["🚶", "🏃"]
MAX_WRONG = 5

GRADES = [
    (80, "20대", "기억력 최상! 두뇌 풀가동 중 🔥"),
    (60, "40대", "무난해요. 가끔 열쇠를 잃어버리는 편 🔑"),
    (40, "60대", "기억이 가물가물... 오늘 뭐 먹었더라? 🤔"),
    (20, "80대", "단어가 혀 끝에서 맴도는 느낌 👴"),
    (0,  "죽기직전", "내 이름이 뭐였더라... 🪦"),
]


class CharacterCanvas(tk.Canvas):
    W, H = 160, 200

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, width=self.W, height=self.H,
                         bg="#ffffff", highlightthickness=1,
                         highlightbackground="#dddddd")
        self._wrong = 0
        self._anim_id: str | None = None
        self._shake = 0
        self.draw()

    def draw(self, dx: int = 0) -> None:
        self.delete("all")
        cx = self.W // 2 + dx

        # 몸통
        self.create_rectangle(cx - 22, 120, cx + 22, 175,
                               fill="#5b8dd9", outline="#3a6ab5", width=2)

        # 팔 (왼쪽)
        self.create_line(cx - 22, 128, cx - 50, 158,
                          fill="#5b8dd9", width=8, capstyle=tk.ROUND)
        # 팔 (오른쪽)
        self.create_line(cx + 22, 128, cx + 50, 158,
                          fill="#5b8dd9", width=8, capstyle=tk.ROUND)

        # 다리 (왼쪽)
        self.create_line(cx - 10, 175, cx - 18, 198,
                          fill="#2c2c2c", width=9, capstyle=tk.ROUND)
        # 다리 (오른쪽)
        self.create_line(cx + 10, 175, cx + 18, 198,
                          fill="#2c2c2c", width=9, capstyle=tk.ROUND)

        # 목
        self.create_rectangle(cx - 8, 105, cx + 8, 122,
                               fill="#f5c5a3", outline="#e0a882", width=1)

        # 얼굴
        self.create_oval(cx - 35, 55, cx + 35, 120,
                          fill="#f5c5a3", outline="#e0a882", width=2)

        # 귀
        self.create_oval(cx - 42, 72, cx - 30, 98,
                          fill="#f5c5a3", outline="#e0a882", width=1)
        self.create_oval(cx + 30, 72, cx + 42, 98,
                          fill="#f5c5a3", outline="#e0a882", width=1)

        # 눈썹
        self.create_line(cx - 22, 74, cx - 10, 70,
                          fill="#4a2c00", width=2, capstyle=tk.ROUND)
        self.create_line(cx + 10, 70, cx + 22, 74,
                          fill="#4a2c00", width=2, capstyle=tk.ROUND)

        # 눈
        self.create_oval(cx - 22, 78, cx - 10, 90,
                          fill="white", outline="#333", width=1.5)
        self.create_oval(cx + 10, 78, cx + 22, 90,
                          fill="white", outline="#333", width=1.5)
        self.create_oval(cx - 18, 82, cx - 14, 86, fill="#222")
        self.create_oval(cx + 14, 82, cx + 18, 86, fill="#222")
        self.create_oval(cx - 17, 82, cx - 15, 84, fill="white")
        self.create_oval(cx + 15, 82, cx + 17, 84, fill="white")

        # 코
        self.create_oval(cx - 4, 91, cx + 4, 98,
                          fill="#e0a882", outline="#c88a60", width=1)

        # 입
        self.create_arc(cx - 14, 100, cx + 14, 116,
                         start=200, extent=140,
                         style=tk.ARC, outline="#c04040", width=2)

        # 볼터치
        self.create_oval(cx - 30, 95, cx - 16, 105,
                          fill="#ffccaa", outline="", stipple="gray50")
        self.create_oval(cx + 16, 95, cx + 30, 105,
                          fill="#ffccaa", outline="", stipple="gray50")

        self._draw_hair(cx)

    def _draw_hair(self, cx: int) -> None:
        w = self._wrong

        # 단계별로 머리카락 줄어듦
        # stage 0: 풍성한 머리
        strands_full = [
            [(cx - 30, 65), (cx - 35, 45), (cx - 28, 28)],
            [(cx - 18, 60), (cx - 20, 38), (cx - 10, 20)],
            [(cx - 5,  58), (cx - 5,  35), (cx + 2,  18)],
            [(cx + 8,  58), (cx + 10, 36), (cx + 18, 19)],
            [(cx + 20, 61), (cx + 24, 40), (cx + 30, 24)],
            [(cx + 30, 67), (cx + 38, 50), (cx + 36, 32)],
        ]

        visible = max(0, len(strands_full) - w)
        strands = strands_full[:visible]

        for pts in strands:
            flat = [coord for p in pts for coord in p]
            self.create_line(*flat, fill="#3a2000", width=4,
                              smooth=True, capstyle=tk.ROUND)

        # 0~2 단계: 정수리 덮개
        if w <= 1:
            self.create_arc(cx - 34, 38, cx + 34, 72,
                             start=0, extent=180,
                             fill="#3a2000", outline="")
        elif w == 2:
            self.create_arc(cx - 20, 44, cx + 20, 68,
                             start=0, extent=180,
                             fill="#3a2000", outline="")
        elif w == 3:
            self.create_arc(cx - 10, 50, cx + 10, 66,
                             start=0, extent=180,
                             fill="#3a2000", outline="")
        # 4단계 이상: 머리 없음, 광택 효과
        if w >= 4:
            self.create_oval(cx - 12, 54, cx + 12, 66,
                              fill="#ffe4c4", outline="#f0c090", width=1)

        # 5단계: 완전 탈모 + 절망 표정
        if w >= MAX_WRONG:
            # 눈을 X 로
            self.create_line(cx - 22, 78, cx - 10, 90, fill="#cc0000", width=2)
            self.create_line(cx - 22, 90, cx - 10, 78, fill="#cc0000", width=2)
            self.create_line(cx + 10, 78, cx + 22, 90, fill="#cc0000", width=2)
            self.create_line(cx + 10, 90, cx + 22, 78, fill="#cc0000", width=2)
            # 땀
            self.create_oval(cx + 32, 60, cx + 38, 68,
                              fill="#88ccff", outline="")
            self.create_polygon(cx + 35, 60, cx + 32, 70, cx + 38, 70,
                                 fill="#88ccff", outline="")

    def register_wrong(self) -> None:
        if self._wrong < MAX_WRONG:
            self._wrong += 1
        self._start_shake(8)

    def _start_shake(self, count: int) -> None:
        if count <= 0:
            self.draw(0)
            return
        dx = 6 if count % 2 == 0 else -6
        self.draw(dx)
        self._anim_id = self.after(60, lambda: self._start_shake(count - 1))

    def reset(self) -> None:
        self._wrong = 0
        self.draw()

    def show_result(self, accuracy: float) -> None:
        self.delete("all")
        for thresh, label, desc in GRADES:
            if accuracy >= thresh:
                break

        color_map = {
            "20대": "#2196F3",
            "40대": "#4CAF50",
            "60대": "#FF9800",
            "80대": "#F44336",
            "죽기직전": "#7B1FA2",
        }
        color = color_map.get(label, "#333")

        self.create_text(self.W // 2, 30,
                          text="당신의 기억력은?",
                          fill="#555", font=("NanumGothic", 10, "bold"))
        self.create_rectangle(20, 50, self.W - 20, 110,
                               fill=color, outline="", width=0)
        self.create_text(self.W // 2, 80,
                          text=label,
                          fill="white", font=("NanumGothic", 28, "bold"))
        self.create_text(self.W // 2, 135,
                          text=desc, fill="#333",
                          font=("NanumGothic", 9),
                          width=self.W - 10, justify=tk.CENTER)
        self.create_text(self.W // 2, 175,
                          text=f"정답률 {accuracy:.0f}%",
                          fill="#888", font=("NanumGothic", 9))


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        self.time_left = TOTAL_TIME
        self.frame_idx = 0
        self._timer_id: str | None = None
        self._next_id: str | None = None
        self.started = False
        self._pool: list[Word] = []

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("580x400")
        root.resizable(False, False)

        self.word_var = tk.StringVar(value="시작 버튼을 눌러주세요")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(main_frame, width=175)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(12, 0), pady=12)
        left.pack_propagate(False)

        self.char_canvas = CharacterCanvas(left)
        self.char_canvas.pack(pady=(8, 4))

        self.wrong_var = tk.StringVar(value=f"오답: 0 / {MAX_WRONG}")
        ttk.Label(left, textvariable=self.wrong_var,
                  font=("NanumGothic", 9)).pack()

        right = ttk.Frame(main_frame)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=12)

        ttk.Label(right, text="영단어").pack(pady=(10, 2))
        ttk.Label(right, textvariable=self.word_var,
                  font=("NanumGothic", 22)).pack()

        self.answer_entry = ttk.Entry(right, font=("NanumGothic", 14),
                                       state="disabled")
        self.answer_entry.pack(pady=10, ipadx=6, ipady=4)
        self.answer_entry.bind("<Return>", self._on_enter)

        buttons = ttk.Frame(right)
        buttons.pack(pady=4)
        self.check_button = ttk.Button(buttons, text="채점",
                                        command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        self.check_button.state(["disabled"])
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6)

        self.start_button = ttk.Button(right, text="시작",
                                        command=self._start_game)
        self.start_button.pack(pady=2)

        ttk.Label(right, textvariable=self.feedback_var).pack(pady=2)
        ttk.Label(right, textvariable=self.score_var).pack()

        timer_frame = ttk.Frame(right)
        timer_frame.pack(pady=(8, 2), fill=tk.X)

        self.runner_label = ttk.Label(timer_frame, text=RUNNER_FRAMES[0],
                                       font=("NanumGothic", 14))
        self.runner_label.pack(side=tk.LEFT)

        self.progress_bar = ttk.Progressbar(timer_frame, maximum=TOTAL_TIME,
                                             value=TOTAL_TIME, length=240)
        self.progress_bar.pack(side=tk.LEFT, padx=(4, 0))

        self.time_label = ttk.Label(right, text=f"{TOTAL_TIME}초",
                                     font=("NanumGothic", 10))
        self.time_label.pack()

    def _start_game(self) -> None:
        self.started = True
        self.start_button.config(state="disabled")
        self.answer_entry.config(state="normal")
        self.check_button.state(["!disabled"])
        self.next_word()
        self._tick()

    def _tick(self) -> None:
        if self.time_left <= 0:
            self._end_game()
            return
        self.time_left -= 1
        self.progress_bar["value"] = self.time_left
        self.time_label.config(text=f"{self.time_left}초")
        self.frame_idx = (self.frame_idx + 1) % len(RUNNER_FRAMES)
        self.runner_label.config(text=RUNNER_FRAMES[self.frame_idx])
        self._timer_id = self.root.after(1000, self._tick)

    def _end_game(self) -> None:
        if self._timer_id:
            self.root.after_cancel(self._timer_id)
        if self._next_id:
            self.root.after_cancel(self._next_id)
        self.answer_entry.config(state="disabled")
        self.check_button.state(["disabled"])
        self.runner_label.config(text="🏁")
        self.progress_bar["value"] = 0
        self.time_label.config(text="0초")
        self.word_var.set("시간 종료!")
        self.feedback_var.set("")
        accuracy = (self.score / self.total * 100) if self.total > 0 else 0
        self.score_var.set(f"최종 점수: {self.score}/{self.total}")
        self.char_canvas.show_result(accuracy)

    def _on_enter(self, event=None) -> None:
        if not self.started:
            return
        if self.checked:
            self.next_word()
        else:
            self.check_current()
            self._next_id = self.answer_entry.after(500, self.next_word)

    def _draw_no_repeat(self) -> Word:
        if not self._pool:
            self._pool = list(self.words)
            self.rng.shuffle(self._pool)
        return self._pool.pop()

    def next_word(self) -> None:
        if self.time_left <= 0:
            return
        self.current = self._draw_no_repeat()
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            self.char_canvas.register_wrong()
            wrong_count = self.total - self.score
            self.wrong_var.set(f"오답: {wrong_count} / {MAX_WRONG}")
            if wrong_count >= MAX_WRONG:
                self.root.after(800, self._end_game)
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])