from __future__ import annotations

import os
import subprocess
from pathlib import Path
import json

import random
import tkinter as tk

from tkinter import ttk, font, messagebox

from vocabulary_quiz_app.quiz_logic import Word, check_answer, draw_word


class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # review stats: term -> {"correct": int, "wrong": int}
        self.stats: dict[str, dict[str, int]] = {}

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        # load persisted words if available
        self.data_file = Path(__file__).parent / "words.json"
        if self.data_file.exists():
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # support legacy format (list of {term, meaning}) and new format with stats
                    if data and isinstance(data, list) and "term" in data[0] and "meaning" in data[0]:
                        self.words = [Word(term=item["term"], meaning=item["meaning"]) for item in data]
                        # load stats if present per item
                        for item in data:
                            term = item.get("term")
                            if term and ("correct" in item or "wrong" in item):
                                self.stats[term] = {"correct": int(item.get("correct", 0)), "wrong": int(item.get("wrong", 0))}
                    elif isinstance(data, dict) and "words" in data:
                        self.words = [Word(term=item["term"], meaning=item["meaning"]) for item in data["words"]]
                        for item in data.get("words", []):
                            term = item.get("term")
                            if term:
                                self.stats[term] = {"correct": int(item.get("correct", 0)), "wrong": int(item.get("wrong", 0))}
            except Exception:
                pass

        root.title("Vocabulary Quiz")
        root.geometry("420x280")
        root.resizable(False, False)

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
        ttk.Button(buttons, text="다음", command=self.next_word).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(buttons, text="단어 관리", command=self.open_manage_dialog).pack(side=tk.LEFT, padx=6)
        # review mode toggle
        self.review_mode_var = tk.BooleanVar(value=False)
        def on_toggle() -> None:
            if self.review_mode_var.get():
                self.feedback_var.set("복습 모드: 켜짐")
            else:
                self.feedback_var.set("")
        ttk.Checkbutton(buttons, text="복습 모드", variable=self.review_mode_var, command=on_toggle).pack(side=tk.LEFT, padx=6)

        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        self.next_word()

    def next_word(self) -> None:
        self.current = self.pick_word()
        self.word_var.set(self.current.term)
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def pick_word(self) -> Word:
        if not self.words:
            raise ValueError("Word list is empty")
        # If review mode is on, prefer words with more wrongs than corrects
        if self.review_mode_var.get():
            candidates = [w for w in self.words if self.stats.get(w.term, {}).get("wrong", 0) > self.stats.get(w.term, {}).get("correct", 0)]
            if not candidates:
                # fallback to words that have any wrongs
                candidates = [w for w in self.words if self.stats.get(w.term, {}).get("wrong", 0) > 0]
            if candidates:
                return self.rng.choice(candidates)
        # defaults to random choice
        return draw_word(self.words, self.rng)

    def check_current(self) -> None:
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
            try:
                play_correct_sound()
            except Exception:
                pass
            # update stats
            s = self.stats.get(self.current.term, {"correct": 0, "wrong": 0})
            s["correct"] = s.get("correct", 0) + 1
            self.stats[self.current.term] = s
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            try:
                play_incorrect_sound()
            except Exception:
                pass
            s = self.stats.get(self.current.term, {"correct": 0, "wrong": 0})
            s["wrong"] = s.get("wrong", 0) + 1
            self.stats[self.current.term] = s
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])
        # persist stats
        try:
            self.save_words()
        except Exception:
            pass

    def save_words(self) -> None:
        try:
            data = []
            for w in self.words:
                item = {"term": w.term, "meaning": w.meaning}
                st = self.stats.get(w.term)
                if st:
                    item["correct"] = int(st.get("correct", 0))
                    item["wrong"] = int(st.get("wrong", 0))
                data.append(item)
            # save as dict to allow future expansion
            out = {"words": data}
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("단어 저장 실패:", e)

    def open_manage_dialog(self) -> None:
        dialog = tk.Toplevel()
        dialog.title("단어 관리")
        dialog.geometry("420x420")
        dialog.resizable(False, False)

        listbox = tk.Listbox(dialog, width=48, height=14)
        listbox.pack(padx=8, pady=(8, 4), fill=tk.BOTH, expand=True)

        def refresh_list() -> None:
            listbox.delete(0, tk.END)
            for w in self.words:
                listbox.insert(tk.END, f"{w.term} — {w.meaning}")

        refresh_list()

        frame = ttk.Frame(dialog)
        frame.pack(padx=8, pady=6, fill=tk.X)

        ttk.Label(frame, text="영단어").grid(row=0, column=0, padx=4, pady=4)
        term_entry = ttk.Entry(frame, width=20)
        term_entry.grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(frame, text="뜻").grid(row=1, column=0, padx=4, pady=4)
        meaning_entry = ttk.Entry(frame, width=20)
        meaning_entry.grid(row=1, column=1, padx=4, pady=4)

        def on_select(evt: tk.Event) -> None:
            sel = listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            w = self.words[idx]
            term_entry.delete(0, tk.END)
            term_entry.insert(0, w.term)
            meaning_entry.delete(0, tk.END)
            meaning_entry.insert(0, w.meaning)

        listbox.bind("<<ListboxSelect>>", on_select)

        def add_word() -> None:
            term = term_entry.get().strip()
            meaning = meaning_entry.get().strip()
            if not term or not meaning:
                messagebox.showwarning("입력 오류", "영단어와 뜻을 모두 입력하세요.")
                return
            # prevent duplicate term
            for w in self.words:
                if w.term == term:
                    messagebox.showwarning("중복", "이미 있는 단어입니다.")
                    return
            self.words.append(Word(term=term, meaning=meaning))
            self.save_words()
            refresh_list()
            term_entry.delete(0, tk.END)
            meaning_entry.delete(0, tk.END)

        def edit_word() -> None:
            sel = listbox.curselection()
            if not sel:
                messagebox.showwarning("선택 오류", "수정할 단어를 선택하세요.")
                return
            idx = sel[0]
            term = term_entry.get().strip()
            meaning = meaning_entry.get().strip()
            if not term or not meaning:
                messagebox.showwarning("입력 오류", "영단어와 뜻을 모두 입력하세요.")
                return
            self.words[idx] = Word(term=term, meaning=meaning)
            self.save_words()
            refresh_list()

        def delete_word() -> None:
            sel = listbox.curselection()
            if not sel:
                messagebox.showwarning("선택 오류", "삭제할 단어를 선택하세요.")
                return
            idx = sel[0]
            if messagebox.askyesno("삭제 확인", "선택한 단어를 삭제하시겠습니까?"):
                del self.words[idx]
                self.save_words()
                refresh_list()
                term_entry.delete(0, tk.END)
                meaning_entry.delete(0, tk.END)

        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=6)
        ttk.Button(btn_frame, text="추가", command=add_word).grid(row=0, column=0, padx=6)
        ttk.Button(btn_frame, text="수정", command=edit_word).grid(row=0, column=1, padx=6)
        ttk.Button(btn_frame, text="삭제", command=delete_word).grid(row=0, column=2, padx=6)
        ttk.Button(btn_frame, text="닫기", command=dialog.destroy).grid(row=0, column=3, padx=6)


def play_sound(filename: str, non_blocking: bool = True) -> None:
    sound_path = Path(__file__).parent / "assets" / filename
    if not sound_path.exists():
        print(f"오디오 파일을 찾을 수 없습니다: {sound_path}")
        return
    if non_blocking:
        subprocess.Popen(["afplay", str(sound_path)])
    else:
        subprocess.run(["afplay", str(sound_path)])


def play_correct_sound(non_blocking: bool = True) -> None:
    play_sound("01_정답입니다.wav", non_blocking=non_blocking)


def play_incorrect_sound(non_blocking: bool = True) -> None:
    play_sound("01_오답입니다.wav", non_blocking=non_blocking)
