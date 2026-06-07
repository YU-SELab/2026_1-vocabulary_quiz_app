from __future__ import annotations

import random
import tkinter as tk

from tkinter import ttk, font

# SessionRecord 추가
from vocabulary_quiz_app.quiz_logic import Word, SessionRecord, check_answer, draw_word

# 나가기 버튼을 눌렀을 때 오늘 학습 단어 요약을 보여주는 창 생성
class SessionSummaryDialog(tk.Toplevel):

    def __init__(self, parent: tk.Tk, session: SessionRecord) -> None:
        super().__init__(parent)
        self.title("오늘의 학습 요약")
        self.resizable(False, False)
        self.grab_set()  # 부모 창 클릭 막는 모달 처리

        self._confirmed = False  # 종료 확정 여부

        # 제목 + 점수 요약
        header = ttk.Frame(self, padding=(16, 12, 16, 4))
        header.pack(fill=tk.X)

        score_text = f"총 {session.total}문제 중 {session.correct_count}개 정답"
        ttk.Label(header, text="📚 오늘의 학습 요약", font=("NanumGothic", 14, "bold")).pack()
        ttk.Label(header, text=score_text, font=("NanumGothic", 11)).pack(pady=(4, 0))

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=16, pady=8)

        # 단어 목록 테이블
        list_frame = ttk.Frame(self, padding=(16, 0, 16, 8))
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("term", "meaning", "result")
        tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=min(len(session.attempts), 10),  # 최대 10행 표시
        )
        tree.heading("term", text="영단어")
        tree.heading("meaning", text="뜻")
        tree.heading("result", text="결과")
        tree.column("term", width=120, anchor=tk.CENTER)
        tree.column("meaning", width=120, anchor=tk.CENTER)
        tree.column("result", width=60, anchor=tk.CENTER)

        # 정답은 파란색, 오답은 빨간색
        tree.tag_configure("correct", foreground="#1565C0")
        tree.tag_configure("wrong", foreground="#B71C1C")

        for word, correct in session.words_seen():
            tag = "correct" if correct else "wrong"
            result_icon = "✅" if correct else "❌"
            tree.insert("", tk.END, values=(word.term, word.meaning, result_icon), tags=(tag,))

        # 항목이 많을 때 스크롤바 연결
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=16, pady=4)

        # 버튼: 계속 학습 / 종료
        btn_frame = ttk.Frame(self, padding=(16, 4, 16, 12))
        btn_frame.pack()

        ttk.Button(btn_frame, text="계속 학습하기", command=self._on_continue).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="종료", command=self._on_exit).pack(side=tk.LEFT, padx=6)

        # 창 X 버튼은 '계속 학습하기'와 동일하게 처리
        self.protocol("WM_DELETE_WINDOW", self._on_continue)
        self._center(parent)

    def _center(self, parent: tk.Tk) -> None:
        self.update_idletasks()
        pw = parent.winfo_x() + parent.winfo_width() // 2
        ph = parent.winfo_y() + parent.winfo_height() // 2
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{pw - w // 2}+{ph - h // 2}")

    def _on_continue(self) -> None:
        self._confirmed = False
        self.destroy()

    def _on_exit(self) -> None:  # ✅ 수정: 원래 내용으로 복구
        self._confirmed = True
        self.destroy()

    @property  # ✅ 수정: 주석을 위로 올리고 들여쓰기 정상화
    def should_exit(self) -> bool:
        # 호출자가 종료 여부를 확인할 때 사용
        return self._confirmed


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        # on_exit에서 root 접근에 필요
        self.root = root
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0
        # 세션 기록
        self.session = SessionRecord()  # ✅ 수정: sexxion → session

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x320")
        root.resizable(False, False)
        # 창 X 버튼도 on_exit으로 변경
        root.protocol("WM_DELETE_WINDOW", self.on_exit)

        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")

        ttk.Label(root, text="영단어").pack(pady=(16, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=12, ipadx=6, ipady=4)

        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="나가기", command=self.on_exit).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = draw_word(self.words, self.rng)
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
        # 결과를 변수로 분리 후 세션에 기록
        correct = check_answer(self.current, user_input)
        self.session.record(self.current, correct)  # ✅ 수정: self.session
        if correct:  # ✅ 수정: check_answer 중복 호출 제거
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])

    def on_exit(self) -> None:
        # 나가기 버튼 또는 창 X 버튼: 요약 다이얼로그 표시 후 종료 여부 결정
        if self.session.total == 0:
            # 한 문제도 풀지 않았으면 요약 없이 바로 종료
            self.root.destroy()
            return

        dialog = SessionSummaryDialog(self.root, self.session)
        self.root.wait_window(dialog)  # 다이얼로그가 닫힐 때까지 대기

        if dialog.should_exit:
            self.root.destroy()
