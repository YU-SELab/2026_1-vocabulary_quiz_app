from __future__ import annotations

import json

from datetime import datetime
from pathlib import Path

from vocabulary_quiz_app.quiz_logic import Word


DEFAULT_PATH = Path("wrong_notes.json")


class WrongNoteStore:
    """오답 단어를 JSON 파일에 누적 저장하는 영속 저장소."""

    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = Path(path)
        self.notes: dict[str, dict] = {}
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                self.notes = json.loads(self.path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.notes = {}
        else:
            self.notes = {}

    def _save(self) -> None:
        self.path.write_text(
            json.dumps(self.notes, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, word: Word, user_answer: str) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        key = word.term
        if key in self.notes:
            self.notes[key]["wrong_count"] += 1
            self.notes[key]["last_wrong_at"] = now
            self.notes[key]["last_user_answer"] = user_answer
        else:
            self.notes[key] = {
                "term": word.term,
                "meaning": word.meaning,
                "wrong_count": 1,
                "last_user_answer": user_answer,
                "first_wrong_at": now,
                "last_wrong_at": now,
            }
        self._save()

    def remove(self, term: str) -> None:
        if term in self.notes:
            self.notes.pop(term)
            self._save()

    def clear(self) -> None:
        self.notes.clear()
        self._save()

    def items(self) -> list[dict]:
        return sorted(
            self.notes.values(),
            key=lambda x: x["wrong_count"],
            reverse=True,
        )

    def terms(self) -> set[str]:
        return set(self.notes.keys())
