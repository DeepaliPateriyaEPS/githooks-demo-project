import os
import subprocess
from pathlib import Path


COMMANDS = {
    "dotnet": {
        "build": ["dotnet", "build"],
        "test": [
            "dotnet",
            "test",
            "tests/DotnetApi.Tests",
        ],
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
) -> bool:

    command = COMMANDS[application][action]
    working_directory = repo_root / APP_DIRECTORIES[application]

    print(f"\n{'=' * 55}")
    print(f"{action.upper()} : {application.upper()}")
    print(f"Command: {' '.join(command)}")
    print(f"{'=' * 55}")
    # Prepare environment variables for the subprocess
    env = os.environ.copy()

    if application == "fastapi":
        env.pop("VIRTUAL_ENV", None)

    try:
        result = subprocess.run(
            command,
            cwd=working_directory,
            env=env,
            shell=False,
            check=False,
        )
    except FileNotFoundError as error:
        print(f"ERROR: Required executable not found: {error}")
        return False

    if result.returncode != 0:
        print(f"\nFAILED: {application} {action}")
        return False

    print(f"\nSUCCESS: {application} {action}")
    return True


def run_applications(
    repo_root: Path,
    applications: list[str],
    action: str,
) -> bool:

    if not applications:
        print("No affected applications. Nothing to execute.")
        return True

    results = []

    for application in applications:
        success = run_application_command(
            repo_root,
            application,
            action,
        )

        results.append(success)

    print(f"\n{'=' * 55}")
    print(f"{action.upper()} SUMMARY")
    print(f"{'=' * 55}")

    return all(results)
