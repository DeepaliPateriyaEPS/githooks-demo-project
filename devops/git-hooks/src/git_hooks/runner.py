
import os
import subprocess
from pathlib import Path
from typing import TypedDict


# ANSI colors
GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RESET = "\033[0m"


class ApplicationResult(TypedDict):
    application: str
    command: str
    success: bool
    stdout: str
    stderr: str


COMMANDS = {
    "dotnet": {
        "build": ["dotnet", "build"],
        "test": ["dotnet", "test", "tests/DotnetApi.Tests"],
    },
    "fastapi": {
        "build": [
            "uv", "run", "--directory", ".",
            "--no-sync", "python", "-m", "compileall", "src"
        ],
        "test": [
            "uv", "run", "--directory", ".",
            "--no-sync", "pytest"
        ],
    },
    "react": {
        "build": ["npm", "run", "build"],
        "test": ["npm", "run", "test"],
    },
    "angular": {
        "build": ["npm", "run", "build"],
        "test": ["npm", "run", "test", "--", "--watch=false"],
    },
}


APP_DIRECTORIES = {
    "dotnet": "backend/dotnet-api",
    "fastapi": "backend/fastapi",
    "react": "frontend/react",
    "angular": "frontend/angular",
}


def run_application_command(
    repo_root: Path,
    application: str,
    action: str,
) -> ApplicationResult:

    command = COMMANDS[application][action]
    working_directory = repo_root / APP_DIRECTORIES[application]

    env = os.environ.copy()

    if application == "fastapi":
        env.pop("VIRTUAL_ENV", None)

    print(
        f"\n{CYAN}[RUNNING] {application.upper()} {action.upper()}{RESET}",
        flush=True,
    )

    try:
        result = subprocess.run(
            command,
            cwd=working_directory,
            env=env,
            shell=False,
            capture_output=True,
            text=True,
            check=False,
        )

        return {
            "application": application,
            "command": " ".join(command),
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

    except FileNotFoundError as error:
        return {
            "application": application,
            "command": " ".join(command),
            "success": False,
            "stdout": "",
            "stderr": str(error),
        }


def run_applications(
    repo_root: Path,
    applications: list[str],
    action: str,
) -> bool:

    if not applications:
        print(f"{GREEN}No affected applications. Nothing to execute.{RESET}")
        return True

    total = len(applications)
    results: list[ApplicationResult] = []

    print(f"\n{CYAN}{'=' * 60}{RESET}")
    print(f"{CYAN}MONOREPO {action.upper()} VALIDATION{RESET}")
    print(f"{CYAN}{'=' * 60}{RESET}")

    for index, application in enumerate(applications, start=1):

        print(
            f"\n[{index}/{total}] Processing {application.upper()}...",
            flush=True,
        )

        result = run_application_command(
            repo_root,
            application,
            action,
        )

        results.append(result)

        if result["success"]:
            print(
                f"{GREEN}[PASSED] {application.upper()}{RESET}",
                flush=True,
            )
        else:
            print(
                f"{RED}[FAILED] {application.upper()}{RESET}",
                flush=True,
            )

    # Separate failed and successful applications
    failed: list[ApplicationResult] = [
        result for result in results if not result["success"]
    ]

    passed: list[ApplicationResult] = [
        result for result in results if result["success"]
    ]

    # Final summary
    print(f"\n{CYAN}{'=' * 60}{RESET}")
    print(f"{CYAN}{action.upper()} VALIDATION SUMMARY{RESET}")
    print(f"{CYAN}{'=' * 60}{RESET}")

    if failed:
        print(f"\n{RED}FAILED APPLICATIONS:{RESET}")

        for result in failed:
            print(f"\n{RED}✗ {result['application'].upper()}{RESET}")
            print(f"Command: {result['command']}")

            if result["stdout"].strip():
                print("\nOutput:")
                print(result["stdout"].rstrip())

            if result["stderr"].strip():
                print("\nErrors:")
                print(result["stderr"].rstrip())

    if passed:
        print(f"\n{GREEN}SUCCESSFUL APPLICATIONS:{RESET}")

        for result in passed:
            print(f"{GREEN}✓ {result['application'].upper()} PASSED{RESET}")

    print(f"\nTotal applications : {total}")
    print(f"{GREEN}Passed             : {len(passed)}{RESET}")
    print(f"{RED}Failed             : {len(failed)}{RESET}")

    print(f"\n{CYAN}{'=' * 60}{RESET}")

    return len(failed) == 0
