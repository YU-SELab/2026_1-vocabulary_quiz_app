import json

from pathlib import Path

from vocabulary_quiz_app.memo_store import MemoStore


def test_get_memo_returns_empty_string_when_file_is_missing(tmp_path: Path) -> None:
    """메모 파일이 아직 없어도 빈 메모로 처리되는지 확인한다."""
    store = MemoStore(tmp_path / "memos.json")

    assert store.get_memo("apple") == ""


def test_save_and_load_memo(tmp_path: Path) -> None:
    """저장한 단어별 메모를 다시 불러올 수 있는지 확인한다."""
    memo_path = tmp_path / "memos.json"
    store = MemoStore(memo_path)

    store.save_memo("apple", "사과는 사각사각")

    assert MemoStore(memo_path).get_memo("apple") == "사과는 사각사각"


def test_blank_memo_removes_existing_memo(tmp_path: Path) -> None:
    """메모 칸을 비워 저장하면 기존 메모가 삭제되는지 확인한다."""
    memo_path = tmp_path / "memos.json"
    store = MemoStore(memo_path)
    store.save_memo("chair", "의자를 채워")

    store.save_memo("chair", "   ")

    assert store.get_memo("chair") == ""
    assert json.loads(memo_path.read_text(encoding="utf-8")) == {}
