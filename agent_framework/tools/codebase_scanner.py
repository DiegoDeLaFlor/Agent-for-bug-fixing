from __future__ import annotations

import subprocess
from pathlib import Path

CODE_FILE_EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".java",
    ".cs",
    ".go",
    ".kt",
    ".kts",
}

EXCLUDED_DIR_NAMES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "artifacts",
    "examples",
}


def _is_relevant_code_file(workspace: Path, file_path: Path) -> bool:
    try:
        relative = file_path.relative_to(workspace)
    except ValueError:
        return False

    if file_path.suffix.lower() not in CODE_FILE_EXTENSIONS:
        return False

    if any(part in EXCLUDED_DIR_NAMES for part in relative.parts):
        return False

    return True


def find_suspected_files(workspace_path: str, search_terms: list[str], limit: int = 10) -> list[str]:
    if not search_terms:
        return []

    workspace = Path(workspace_path)
    if not workspace.exists():
        return []

    pattern = "|".join(term for term in search_terms if term)
    if not pattern:
        return []

    try:
        command = ["rg", "-l", "-i", pattern, str(workspace)]
        result = subprocess.run(command, check=False, capture_output=True, text=True)
        if result.returncode in (0, 1):
            lines = [
                line.strip()
                for line in result.stdout.splitlines()
                if line.strip() and _is_relevant_code_file(workspace, Path(line.strip()))
            ]
            return lines[:limit]
    except (FileNotFoundError, OSError):
        pass

    matches: list[str] = []
    lowered_terms = [term.lower() for term in search_terms if term]
    for file in workspace.rglob("*"):
        if not file.is_file():
            continue
        if not _is_relevant_code_file(workspace, file):
            continue
        try:
            content = file.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            continue

        if any(term in content for term in lowered_terms):
            matches.append(str(file))
            if len(matches) >= limit:
                break

    return matches
