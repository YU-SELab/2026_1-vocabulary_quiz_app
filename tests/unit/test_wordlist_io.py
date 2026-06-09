from __future__ import annotations

from pathlib import Path

import pytest

from vocabulary_quiz_app.quiz_logic import Word
from vocabulary_quiz_app.wordlist_io import (
    WordlistError,
    dumps_csv,
    dumps_json,
    load_words,
    loads_csv,
    loads_json,
    save_words,
)

SAMPLE = [Word(term="apple", meaning="사과"), Word(term="book", meaning="책")]


def test_csv_round_trip() -> None:
    assert loads_csv(dumps_csv(SAMPLE)) == SAMPLE


def test_json_round_trip() -> None:
    assert loads_json(dumps_json(SAMPLE)) == SAMPLE


def test_loads_csv_skips_header_and_blank_lines() -> None:
    text = "term,meaning\napple,사과\n\nbook,책\n"
    assert loads_csv(text) == SAMPLE


def test_loads_csv_without_header() -> None:
    assert loads_csv("apple,사과\nbook,책\n") == SAMPLE


def test_loads_csv_strips_surrounding_whitespace() -> None:
    assert loads_csv("  apple , 사과 \n") == [Word(term="apple", meaning="사과")]


def test_loads_csv_missing_column_raises() -> None:
    with pytest.raises(WordlistError):
        loads_csv("apple\n")


def test_loads_csv_empty_field_raises() -> None:
    with pytest.raises(WordlistError):
        loads_csv("apple,\n")


def test_loads_csv_control_character_rejected() -> None:
    with pytest.raises(WordlistError):
        loads_csv("apple,사\t과\n")


def test_duplicate_term_rejected_case_insensitive() -> None:
    with pytest.raises(WordlistError):
        loads_csv("apple,사과\nAPPLE,또사과\n")


def test_empty_wordlist_rejected() -> None:
    with pytest.raises(WordlistError):
        loads_csv("term,meaning\n")


def test_field_length_limit_enforced() -> None:
    with pytest.raises(WordlistError):
        loads_csv(f"{'a' * 200},사과\n")


def test_loads_json_rejects_non_list() -> None:
    with pytest.raises(WordlistError):
        loads_json('{"term": "apple", "meaning": "사과"}')


def test_loads_json_rejects_non_string_fields() -> None:
    with pytest.raises(WordlistError):
        loads_json('[{"term": "apple", "meaning": 1}]')


def test_loads_json_missing_key_raises() -> None:
    with pytest.raises(WordlistError):
        loads_json('[{"term": "apple"}]')


def test_loads_json_invalid_syntax_raises() -> None:
    with pytest.raises(WordlistError):
        loads_json("not json at all")


def test_load_words_csv_file(tmp_path: Path) -> None:
    path = tmp_path / "words.csv"
    path.write_text(dumps_csv(SAMPLE), encoding="utf-8")
    assert load_words(path) == SAMPLE


def test_load_words_json_file(tmp_path: Path) -> None:
    path = tmp_path / "words.json"
    path.write_text(dumps_json(SAMPLE), encoding="utf-8")
    assert load_words(path) == SAMPLE


def test_load_words_handles_utf8_bom(tmp_path: Path) -> None:
    path = tmp_path / "words.csv"
    path.write_text(dumps_csv(SAMPLE), encoding="utf-8-sig")
    assert load_words(path) == SAMPLE


def test_load_words_unknown_extension_raises(tmp_path: Path) -> None:
    path = tmp_path / "words.txt"
    path.write_text("apple,사과\n", encoding="utf-8")
    with pytest.raises(WordlistError):
        load_words(path)


def test_load_words_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(WordlistError):
        load_words(tmp_path / "does_not_exist.csv")


def test_save_words_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "out.json"
    save_words(SAMPLE, path)
    assert load_words(path) == SAMPLE


def test_save_words_unknown_extension_raises(tmp_path: Path) -> None:
    with pytest.raises(WordlistError):
        save_words(SAMPLE, tmp_path / "out.txt")
