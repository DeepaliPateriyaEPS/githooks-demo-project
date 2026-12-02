
import argparse
import sys

from git_hooks.detector import (
    get_repo_root,
    get_staged_files,
    get_pushed_files,
    detect_applications,
)

from git_hooks.runner import run_applications


def main():
    parser = argparse.ArgumentParser(
        description="Monorepo Git Hooks Validation Engine"
    )

    parser.add_argument(
        "action",
        choices=["build", "test"],
        help="Build or test affected applications",
    )

    args = parser.parse_args()

    try:
        repo_root = get_repo_root()

        print("\nGit Hooks Validation Engine")
        print(f"Action: {args.action.upper()}")

        if args.action == "build":
            changed_files = get_staged_files(repo_root)
        else:
            changed_files = get_pushed_files(repo_root)

        print("\nChanged files:")

        if not changed_files:
            print("No changed files detected.")
            return 0

        for file_path in sorted(changed_files):
            print(f"  - {file_path}")

        affected_apps = detect_applications(changed_files)

        print("\nAffected applications:")

        for app in affected_apps:
            print(f"  - {app}")

        success = run_applications(
            repo_root,
            affected_apps,
            args.action,
        )

        if not success:
            print("\nValidation failed.")
            return 1

        print("\nAll validations passed.")
        return 0

    except Exception as error:
        print(f"\nERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
