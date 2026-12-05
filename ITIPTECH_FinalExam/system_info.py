import getpass
import os
import platform
import sys
from pathlib import Path


def get_current_user() -> str:
    try:
        return getpass.getuser()
    except (OSError, KeyError, ImportError):
        return os.environ.get("USER") or os.environ.get("USERNAME") or "Unknown"


def verify_paths(project_root: Path) -> bool:
    data_dir = Path("Data")
    students_xml = data_dir / "students.xml"
    reports_dir = Path("Reports")
    backups_dir = Path("Backups")
    logs_dir = Path("Logs")

    all_valid = True

    print("\n--- Project Directory & File Verification ---")

    reports_status = "[EXISTS]"
    if not reports_dir.exists():
        try:
            reports_dir.mkdir(exist_ok=True)
            reports_status = "[CREATED]"
        except PermissionError as exc:
            print(f"[ERROR]   Permission denied creating {reports_dir}: {exc}")
            reports_status = "[FAILED]"
            all_valid = False
        except OSError as exc:
            print(f"[ERROR]   OS error creating {reports_dir}: {exc}")
            reports_status = "[FAILED]"
            all_valid = False
    elif not reports_dir.is_dir():
        reports_status = "[INVALID - NOT A DIRECTORY]"
        all_valid = False

    checks = [
        ("Data directory", data_dir, True),
        ("Input XML file", students_xml, False),
        ("Reports directory", reports_dir, True),
        ("Backups directory", backups_dir, True),
        ("Logs directory", logs_dir, True),
    ]

    for label, rel_path, expect_dir in checks:
        try:
            resolved = rel_path.resolve()
            if not resolved.is_relative_to(project_root):
                print(f"[BLOCKED] {label:<20} -> Path escapes project root: {rel_path}")
                all_valid = False
                continue

            if rel_path == reports_dir:
                print(f"{reports_status:<10} {label:<20} -> {rel_path}")
                continue

            if rel_path.exists():
                if expect_dir and not rel_path.is_dir():
                    print(f"[INVALID]  {label:<20} -> {rel_path} (expected directory)")
                    all_valid = False
                elif not expect_dir and not rel_path.is_file():
                    print(f"[INVALID]  {label:<20} -> {rel_path} (expected file)")
                    all_valid = False
                else:
                    print(f"[EXISTS]   {label:<20} -> {rel_path}")
            else:
                print(f"[MISSING]  {label:<20} -> {rel_path}")
                all_valid = False
        except OSError as exc:
            print(f"[ERROR]    {label:<20} -> {exc}")
            all_valid = False

    return all_valid


def main() -> int:
    try:
        project_root = Path.cwd().resolve()
    except OSError as exc:
        print(f"Error determining working directory: {exc}", file=sys.stderr)
        return 1

    print("=== System & Environment Information ===")
    print(f"OS Name              : {platform.system()} ({os.name})")
    print(f"OS Release / Version : {platform.release()} | {platform.version()}")
    print(f"Machine Architecture : {platform.machine()}")
    print(f"Python Version       : {platform.python_version()}")
    print(f"Logged-in User       : {get_current_user()}")
    print(f"Working Directory    : {project_root}")

    all_valid = verify_paths(project_root)
    if not all_valid:
        print("\nVerification completed with missing or invalid paths.")
        return 1

    print("\nAll required project paths verified successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
