from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path.home() / ".vocabulary_quiz_history.json"


@dataclass
class QuizResult:
    date: str        # ISO 형식 날짜/시각
    score: int       # 맞힌 개수
    total: int       # 전체 문제 수
    accuracy: float  # 정답률 (0.0 ~ 1.0)

    @staticmethod
    def create(score: int, total: int) -> "QuizResult":
        accuracy = score / total if total > 0 else 0.0
        return QuizResult(
            date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            score=score,
            total=total,
            accuracy=round(accuracy, 4),
        )

    def accuracy_percent(self) -> str:
        return f"{self.accuracy * 100:.1f}%"


def save_result(result: QuizResult, path: Path = HISTORY_FILE) -> None:
    """퀴즈 결과를 JSON 파일에 누적 저장한다."""
    history = load_history(path)
    history.append(asdict(result))
    path.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


def load_history(path: Path = HISTORY_FILE) -> list[dict]:
    """저장된 결과 목록을 불러온다. 파일이 없으면 빈 목록을 반환한다."""
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def load_results(path: Path = HISTORY_FILE) -> list[QuizResult]:
    """저장된 결과를 QuizResult 객체 목록으로 반환한다."""
    return [QuizResult(**entry) for entry in load_history(path)]
