"""
CSV/JSON 파일로 단어장 가져오기/내보내기 기능 모듈
"""

from __future__ import annotations

import csv
import io
import json
import unicodedata

from pathlib import Path

from vocabulary_quiz_app.quiz_logic import Word

MAX_FIELD_LENGTH = 100


class WordlistError(Exception):
    """파일을 못 읽거나 검증에 걸렸을 때 던지는 예외."""


def _sanitize_field(value: str, *, field: str, location: str) -> str:
    # 서로 다르게 취급되는거 방지
    normalized = unicodedata.normalize("NFC", value)

    if any(unicodedata.category(ch) == "Cc" for ch in normalized):
        raise WordlistError(
            f"{location}: '{field}' 필드에 제어 문자가 포함되어 있습니다."
        )
    cleaned = normalized.strip()
    if not cleaned:
        raise WordlistError(f"{location}: '{field}' 필드가 비어 있습니다.")
    if len(cleaned) > MAX_FIELD_LENGTH:
        raise WordlistError(
            f"{location}: '{field}' 필드가 너무 깁니다 (최대 {MAX_FIELD_LENGTH}자)."
        )
    return cleaned


def _build_words(rows: list[tuple[str, str]]) -> list[Word]:
    words: list[Word] = []
    seen: dict[str, int] = {}
    for index, (term, meaning) in enumerate(rows, start=1):
        location = f"{index}번째 단어"
        clean_term = _sanitize_field(term, field="term", location=location)
        clean_meaning = _sanitize_field(meaning, field="meaning", location=location)
        key = clean_term.casefold()
        if key in seen:
            raise WordlistError(
                f"{location}: 단어 '{clean_term}'가 {seen[key]}번째 단어와 중복됩니다."
            )
        seen[key] = index
        words.append(Word(term=clean_term, meaning=clean_meaning))
    if not words:
        raise WordlistError("단어가 하나도 없습니다.")
    return words


def _looks_like_header(record: list[str]) -> bool:
    return [cell.strip().casefold() for cell in record[:2]] == ["term", "meaning"]


def loads_csv(text: str) -> list[Word]:
    """'term,meaning' 형태의 CSV 문자열을 검증된 단어 목록으로 바꿈."""
    try:
        records = list(csv.reader(io.StringIO(text)))
    except csv.Error as exc:
        raise WordlistError(f"CSV 형식이 올바르지 않습니다: {exc}") from exc

    rows: list[tuple[str, str]] = []
    header_checked = False
    for record in records:
        if not record or all(not cell.strip() for cell in record):
            continue
        if not header_checked:
            header_checked = True
            if _looks_like_header(record):
                continue
        if len(record) < 2:
            raise WordlistError(
                f"각 줄에는 'term,meaning' 두 개의 열이 필요합니다: {record!r}"
            )
        rows.append((record[0], record[1]))
    return _build_words(rows)


def loads_json(text: str) -> list[Word]:
    """{"term": ..., "meaning": ...} 객체들의 배열인 JSON 을 파싱함."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise WordlistError(f"JSON 형식이 올바르지 않습니다: {exc}") from exc

    if not isinstance(data, list):
        raise WordlistError("JSON 최상위는 단어 객체의 배열이어야 합니다.")

    rows: list[tuple[str, str]] = []
    for index, item in enumerate(data, start=1):
        location = f"{index}번째 항목"
        if not isinstance(item, dict):
            raise WordlistError(f"{location}: 객체(object) 형태가 아닙니다.")
        term = item.get("term")
        meaning = item.get("meaning")
        if not isinstance(term, str) or not isinstance(meaning, str):
            raise WordlistError(
                f"{location}: 'term'과 'meaning'은 문자열이어야 합니다."
            )
        rows.append((term, meaning))
    return _build_words(rows)


def dumps_csv(words: list[Word]) -> str:
    """단어 목록을 'term,meaning' 헤더가 붙은 CSV 문자열로 만듦."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["term", "meaning"])
    for word in words:
        writer.writerow([word.term, word.meaning])
    return buffer.getvalue()


def dumps_json(words: list[Word]) -> str:
    """단어 목록을 보기 좋게 들여쓴 JSON 문자열로 만듦. 한글은 그대로 저장됨."""
    payload = [{"term": word.term, "meaning": word.meaning} for word in words]
    return json.dumps(payload, ensure_ascii=False, indent=2)


def load_words(path: str | Path) -> list[Word]:
    """'.csv' 또는 '.json' 파일에서 단어장을 읽고 검증함."""
    file_path = Path(path)
    try:
        # utf-8-sig 로 읽으면 엑셀 같은 데서 붙이는 BOM 을 알아서 떼줌.
        text = file_path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise WordlistError(f"파일을 찾을 수 없습니다: {file_path}") from exc
    except UnicodeDecodeError as exc:
        raise WordlistError(f"파일을 UTF-8로 읽을 수 없습니다: {file_path}") from exc

    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return loads_csv(text)
    if suffix == ".json":
        return loads_json(text)
    raise WordlistError(
        f"지원하지 않는 확장자입니다: '{suffix or '없음'}' (.csv 또는 .json 사용)"
    )


def save_words(words: list[Word], path: str | Path) -> None:
    """단어 목록을 '.csv' 또는 '.json' 파일로 저장함."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        text = dumps_csv(words)
    elif suffix == ".json":
        text = dumps_json(words)
    else:
        raise WordlistError(
            f"지원하지 않는 확장자입니다: '{suffix or '없음'}' (.csv 또는 .json 사용)"
        )
    file_path.write_text(text, encoding="utf-8")
