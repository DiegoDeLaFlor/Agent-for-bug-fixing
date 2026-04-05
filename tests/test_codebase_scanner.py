from __future__ import annotations

from agent_framework.tools.codebase_scanner import find_suspected_files


def test_find_suspected_files_excludes_non_code_and_technical_paths(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "examples").mkdir()
    (tmp_path / ".git" / "hooks").mkdir(parents=True)

    source = tmp_path / "src" / "calc.py"
    source.write_text("def calc_total():\n    return discount + tax\n", encoding="utf-8")

    example_ticket = tmp_path / "examples" / "sample_bug_ticket.json"
    example_ticket.write_text('{"title": "discount tax"}', encoding="utf-8")

    hook_file = tmp_path / ".git" / "hooks" / "pre-commit"
    hook_file.write_text("discount tax", encoding="utf-8")

    matches = find_suspected_files(str(tmp_path), ["discount", "tax"], limit=10)

    assert str(source) in matches
    assert str(example_ticket) not in matches
    assert str(hook_file) not in matches
