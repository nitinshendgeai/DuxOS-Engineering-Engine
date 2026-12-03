from pathlib import Path

from duxos_engine.scanner import scan_repository


def test_scans_files_and_detects_stack(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("fastapi\n", encoding="utf-8")
    (tmp_path / "app.py").write_text("print('hello')\n", encoding="utf-8")
    (tmp_path / "mobile").mkdir()
    (tmp_path / "mobile" / "pubspec.yaml").write_text("name: sample\n", encoding="utf-8")

    result = scan_repository("sample", tmp_path)

    assert {item.path for item in result.files} == {
        "requirements.txt", "app.py", "mobile/pubspec.yaml"
    }
    assert "python" in result.stacks
    assert "flutter/dart" in result.stacks


def test_excludes_secret_files_and_generated_directories(tmp_path: Path):
    (tmp_path / ".env").write_text("SECRET=value", encoding="utf-8")
    (tmp_path / "service.pem").write_text("private key", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "library.js").write_text("ignored", encoding="utf-8")
    (tmp_path / "safe.py").write_text("pass\n", encoding="utf-8")

    result = scan_repository("sample", tmp_path)

    paths = {item.path for item in result.files}
    assert paths == {"safe.py"}
    assert result.excluded_count >= 3


def test_rejects_invalid_app_identifier(tmp_path: Path):
    try:
        scan_repository("../bad", tmp_path)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected invalid app identifier to fail")
