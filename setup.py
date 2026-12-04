
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def run_command(name, command):
    print(f"\n{CYAN}[RUNNING] {name}{RESET}", flush=True)

    try:
        result = subprocess.run(
            command,
            cwd=ROOT_DIR,
            shell=False,
            check=False,
        )
    except OSError as error:
        print(f"{RED}[ERROR] {error}{RESET}")
        return False

    if result.returncode != 0:
        print(f"{RED}[FAILED] {name}{RESET}")
        return False

    print(f"{GREEN}[PASSED] {name}{RESET}")
    return True


def check_tools():
    print(f"\n{CYAN}Checking required tools...{RESET}")

    required_tools = ["git", "uv"]
    missing = []

    for tool in required_tools:
        if shutil.which(tool):
            print(f"{GREEN}✓ {tool} found{RESET}")
        else:
            print(f"{RED}✗ {tool} not found{RESET}")
            missing.append(tool)

    if missing:
        print(f"\n{RED}Missing tools: {', '.join(missing)}{RESET}")
        return False

    return True


def check_repository():
    config_file = ROOT_DIR / ".pre-commit-config.yaml"
    hooks_project = ROOT_DIR / "devops/git-hooks/pyproject.toml"

    if not config_file.exists():
        print(f"{RED}Missing .pre-commit-config.yaml{RESET}")
        return False

    if not hooks_project.exists():
        print(f"{RED}Missing Git Hooks Python project{RESET}")
        return False

    result = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        print(f"{RED}Not inside a Git repository.{RESET}")
        return False

    return True


def setup_hooks_environment():
    print(f"\n{CYAN}Checking Git Hooks dependencies...{RESET}")

    check_command = [
        "uv", "sync",
        "--check",
        "--directory", "devops/git-hooks",
    ]

    result = subprocess.run(
        check_command,
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode == 0:
        print(
            f"{GREEN}[SKIPPED] Git Hooks dependencies are up to date.{RESET}"
        )
        return True

    print(
        f"{YELLOW}[INSTALLING] Git Hooks dependencies are missing "
        f"or outdated.{RESET}"
    )

    return run_command(
        "Synchronize Git Hooks dependencies",
        [
            "uv", "sync",
            "--directory", "devops/git-hooks",
        ],
    )


def install_hooks():
    commands = [
        (
            "Install pre-commit hook",
            [
                "uv", "run",
                "--directory", "devops/git-hooks",
                "pre-commit", "install",
            ],
        ),
        (
            "Install pre-push hook",
            [
                "uv", "run",
                "--directory", "devops/git-hooks",
                "pre-commit", "install",
                "--hook-type", "pre-push",
            ],
        ),
    ]

    for name, command in commands:
        if not run_command(name, command):
            return False

    return True


def main():
    print(f"\n{CYAN}{'=' * 55}{RESET}")
    print(f"{CYAN}MONOREPO GIT HOOKS SETUP{RESET}")
    print(f"{CYAN}{'=' * 55}{RESET}")

    if not check_repository():
        return 1

    if not check_tools():
        return 1

    if not setup_hooks_environment():
        return 1

    if not install_hooks():
        return 1

    print(f"\n{CYAN}{'=' * 55}{RESET}")
    print(f"{GREEN}GIT HOOKS SETUP COMPLETED SUCCESSFULLY!{RESET}")
    print(f"{CYAN}{'=' * 55}{RESET}")

    print("\nConfigured hooks:")
    print(f"{GREEN}✓ Pre-commit: Build affected applications{RESET}")
    print(f"{GREEN}✓ Pre-push: Test affected applications{RESET}")

    print("\nYou can now use normal Git commands:")
    print('  git commit -m "your commit message"')
    print("  git push origin main")

    return 0


if __name__ == "__main__":
    sys.exit(main())
