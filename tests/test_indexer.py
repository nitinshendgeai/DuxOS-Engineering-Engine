from pathlib import Path

from duxos_engine.indexer import compare_scan, load_index, save_index
from duxos_engine.scanner import scan_repository


def test_index_round_trip_and_detects_changes(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    source = repo / "main.py"
    source.write_text("first\n", encoding="utf-8")
    result1 = scan_repository("demo", repo)
    index_dir = tmp_path / "index"
    save_index(result1, index_dir)

    source.write_text("second\n", encoding="utf-8")
    (repo / "new.py").write_text("new\n", encoding="utf-8")
    result2 = scan_repository("demo", repo)
    previous = load_index(index_dir, "demo")
    changes = compare_scan(result2, previous)

    assert changes["modified"] == ["main.py"]
    assert changes["added"] == ["new.py"]
    assert changes["deleted"] == []
    assert changes["unchanged"] == []
