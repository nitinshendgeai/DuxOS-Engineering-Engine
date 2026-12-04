
from pathlib import Path

from duxos_engine.scanner import scan_repository


def test_scans_files_and_detects_stack(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("fastapi\n", encoding="utf-8")
    (tmp_path / "app.py").write_text("print('hello')\n", encoding="utf-8")
    (tmp_path / "mobile").mkdir()
    (tmp_path / "mobile" / "pubspec.yaml").write_text(
        "name: sample\n", encoding="utf-8"
    )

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
    (tmp_path / "node_modules" / "library.js").write_text(
        "ignored", encoding="utf-8"
    )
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


def test_excludes_test_venv_and_claude_worktrees(tmp_path: Path):
    (tmp_path / "app.py").write_text("pass\n", encoding="utf-8")

    test_venv = tmp_path / "test_venv" / "lib" / "site-packages"
    test_venv.mkdir(parents=True)
    (test_venv / "package.py").write_text("ignored\n", encoding="utf-8")

    worktree = tmp_path / ".claude" / "worktrees" / "duplicate"
    worktree.mkdir(parents=True)
    (worktree / "duplicate_app.py").write_text(
        "ignored\n", encoding="utf-8"
    )

    result = scan_repository("sample", tmp_path)

    assert {item.path for item in result.files} == {"app.py"}


def test_detects_custom_python_virtual_environment(tmp_path: Path):
    (tmp_path / "app.py").write_text("pass\n", encoding="utf-8")

    custom_env = tmp_path / "custom_python_env"
    custom_env.mkdir()
    (custom_env / "pyvenv.cfg").write_text(
        "home = /usr/local/bin\n", encoding="utf-8"
    )
    (custom_env / "package.py").write_text("ignored\n", encoding="utf-8")

    result = scan_repository("sample", tmp_path)

    assert {item.path for item in result.files} == {"app.py"}


def test_excludes_local_claude_settings(tmp_path: Path):
    claude = tmp_path / ".claude"
    claude.mkdir()

    (claude / "settings.json").write_text(
        '{"project": true}', encoding="utf-8"
    )
    (claude / "settings.local.json").write_text(
        '{"local": true}', encoding="utf-8"
    )

    result = scan_repository("sample", tmp_path)

    assert {item.path for item in result.files} == {
        ".claude/settings.json"
    }
