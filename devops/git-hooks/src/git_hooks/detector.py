
import os
import subprocess
from pathlib import Path


APPLICATIONS = {
    "dotnet": "backend/dotnet-api/",
    "fastapi": "backend/fastapi/",
    "react": "frontend/react/",
    "angular": "frontend/angular/",
}


def get_repo_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
    )
    return Path(result.stdout.strip())


def run_git_command(repo_root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        capture_output=True,
        check=True,
    )
    return result.stdout


def decode_paths(output: bytes) -> set[str]:
    return {
        path.decode("utf-8", errors="surrogateescape")
        for path in output.split(b"\0")
        if path
    }


def get_staged_files(repo_root: Path) -> set[str]:
    output = run_git_command(
        repo_root,
        "diff",
        "--cached",
        "--name-only",
        "-z",
        "--diff-filter=ACMRD",
    )

    return decode_paths(output)


def get_pushed_files(repo_root: Path) -> set[str]:
    from_ref = os.environ.get("PRE_COMMIT_FROM_REF")
    to_ref = os.environ.get("PRE_COMMIT_TO_REF")

    # Initial push: pre-commit may run in all-files mode
    # without providing revision environment variables.
    if not from_ref or not to_ref:
        print("Initial push or all-files mode detected.")
        print("Checking all tracked repository files.")

        output = run_git_command(
            repo_root,
            "ls-files",
            "-z",
        )
        return decode_paths(output)

    print(f"Push starting revision: {from_ref}")
    print(f"Push ending revision:   {to_ref}")

    output = run_git_command(
        repo_root,
        "diff",
        "--name-only",
        "-z",
        "--diff-filter=ACMRD",
        f"{from_ref}...{to_ref}",
    )

    return decode_paths(output)


def detect_applications(changed_files: set[str]) -> list[str]:
    affected = []

    for app, directory in APPLICATIONS.items():
        if any(
            file_path.startswith(directory)
            for file_path in changed_files
        ):
            affected.append(app)

    return sorted(affected)
