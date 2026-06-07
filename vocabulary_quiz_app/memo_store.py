from __future__ import annotations

import json

from pathlib import Path


# 개인 학습 메모 파일은 프로젝트 루트에 저장한다.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MEMO_FILE = PROJECT_ROOT / "study_memos.json"


class MemoStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path if path is not None else DEFAULT_MEMO_FILE

    def get_memo(self, term: str) -> str:
        return self.load_all().get(term, "")

    def save_memo(self, term: str, memo: str) -> None:
        memos = self.load_all()
        normalized_memo = memo.strip()
        if normalized_memo:
            memos[term] = normalized_memo
        else:
            memos.pop(term, None)
        self._write_all(memos)

    def load_all(self) -> dict[str, str]:
        if not self.path.exists():
            return {}

        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            # 메모 파일이 깨져 있어도 퀴즈 앱 실행은 막지 않는다.
            return {}

        if not isinstance(data, dict):
            return {}

        return {
            str(term): memo
            for term, memo in data.items()
            if isinstance(memo, str)
        }

    def _write_all(self, memos: dict[str, str]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(memos, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
