"""Template test: copy its structure, not its contents.

Copy to tests/test_<module>.py. It shows this project's test conventions:
- one behaviour per test, named test_<expected_behaviour>, annotated -> None
- files only under tmp_path, never real data
- the happy path, every except branch, the defaults, and edge cases are covered
- parametrize for many inputs, mock.patch for outside calls, caplog for key log messages
"""

import json
import logging
from pathlib import Path
from typing import Any
from unittest import mock

import pytest
from src.data.records import batch_records, load_records

RECORDS: list[dict[str, Any]] = [{"id": 1}, {"id": 2}, {"id": 3}]


@pytest.fixture
def records_file(tmp_path: Path) -> Path:
    path = tmp_path / "records.json"
    path.write_text(json.dumps(RECORDS), encoding="utf-8")
    return path


def test_load_records_returns_file_contents(records_file: Path) -> None:
    assert load_records(records_path=records_file) == RECORDS


def test_load_records_logs_record_count(
    records_file: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="src.data.records"):
        load_records(records_path=records_file)

    assert "Loaded 3 records" in caplog.text


def test_load_records_default_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    default_file = tmp_path / "data" / "02-preprocessed" / "records.json"
    default_file.parent.mkdir(parents=True)
    default_file.write_text(json.dumps(RECORDS), encoding="utf-8")

    assert load_records() == RECORDS


def test_load_records_missing_file_returns_empty_list(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger="src.data.records"):
        result = load_records(records_path=tmp_path / "missing.json")

    assert result == []
    assert "Records file not found" in caplog.text


def test_load_records_invalid_json_raises_value_error(tmp_path: Path) -> None:
    bad_file = tmp_path / "broken.json"
    bad_file.write_text("{not json", encoding="utf-8")

    with pytest.raises(ValueError, match="not valid JSON"):
        load_records(records_path=bad_file)


def test_load_records_does_not_swallow_other_errors(records_file: Path) -> None:
    with (
        mock.patch("builtins.open", side_effect=PermissionError("no access")),
        pytest.raises(PermissionError),
    ):
        load_records(records_path=records_file)


@pytest.mark.parametrize(
    ("batch_size", "expected"),
    [
        (1, [[{"id": 1}], [{"id": 2}], [{"id": 3}]]),
        (2, [[{"id": 1}, {"id": 2}], [{"id": 3}]]),
        (3, [RECORDS]),
        (10, [RECORDS]),
    ],
)
def test_batch_records_splits_into_batches(
    batch_size: int, expected: list[list[dict[str, Any]]]
) -> None:
    assert batch_records(RECORDS, batch_size=batch_size) == expected


def test_batch_records_default_batch_size_is_32() -> None:
    records = [{"id": number} for number in range(33)]

    assert [len(batch) for batch in batch_records(records)] == [32, 1]


def test_batch_records_empty_input_returns_no_batches() -> None:
    assert batch_records([]) == []


@pytest.mark.parametrize("batch_size", [0, -1])
def test_batch_records_rejects_batch_size_below_one(batch_size: int) -> None:
    with pytest.raises(ValueError, match="at least 1"):
        batch_records(RECORDS, batch_size=batch_size)
