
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

        print("\nMONOREPO GIT HOOKS ENGINE")
        print(f"Action: {args.action.upper()}")

        if args.action == "build":
            changed_files = get_staged_files(repo_root)
        else:
            changed_files = get_pushed_files(repo_root)

        if not changed_files:
            print("\nNo changed files detected.")
            print("Nothing to validate.")
            return 0

        affected_apps = detect_applications(changed_files)

        print(f"\nChanged files detected: {len(changed_files)}")
        print(f"Affected applications: {len(affected_apps)}")

        if not affected_apps:
            print("\nNo application directories were affected.")
            print("Nothing to validate.")
            return 0

        success = run_applications(
            repo_root,
            affected_apps,
            args.action,
        )

        return 0 if success else 1

    except Exception as error:
        print(f"\nERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
