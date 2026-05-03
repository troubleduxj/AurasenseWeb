from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    REPO_ROOT / "README.md",
    REPO_ROOT / "docs" / "21-framework-maturity-assessment.md",
    REPO_ROOT / "docs" / "23-framework-release-and-deployment-guide.md",
    REPO_ROOT / "docs" / "24-framework-example-matrix.md",
    REPO_ROOT / "docs" / "25-shared-component-showcase-guide.md",
    REPO_ROOT / "docs" / "framework-architecture.md",
    REPO_ROOT / "docs" / "plugin-development-guide.md",
]

REQUIRED_SNIPPETS = {
    REPO_ROOT / "README.md": [
        "scripts/run-framework-regression.ps1",
        "docs/23-framework-release-and-deployment-guide.md",
    ],
    REPO_ROOT / "docs" / "21-framework-maturity-assessment.md": [
        "FND-15",
        "scripts/run-framework-regression.ps1",
    ],
    REPO_ROOT / "docs" / "23-framework-release-and-deployment-guide.md": [
        "scripts/run-framework-regression.ps1",
        "docs/plugin-development-guide.md",
    ],
    REPO_ROOT / "docs" / "24-framework-example-matrix.md": [
        "EX-01",
        "docs/23-framework-release-and-deployment-guide.md",
    ],
    REPO_ROOT / "docs" / "25-shared-component-showcase-guide.md": [
        "/platform/component-showcase",
        "docs/24-framework-example-matrix.md",
    ],
    REPO_ROOT / "docs" / "plugin-development-guide.md": [
        "create-monitor-platform plugin:create",
        "tests/unit/test_framework_boundaries.py",
    ],
}


def main() -> int:
    errors: list[str] = []

    for file_path in REQUIRED_FILES:
      if not file_path.exists():
          errors.append(f"Missing required framework document: {file_path}")
          continue

      content = file_path.read_text(encoding="utf-8")
      for snippet in REQUIRED_SNIPPETS.get(file_path, []):
          if snippet not in content:
              errors.append(
                  f"Required snippet '{snippet}' not found in {file_path}"
              )

    if errors:
        print("Framework documentation validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Framework documentation validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
