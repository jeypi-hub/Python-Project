import argparse
import datetime
import logging
import shutil
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Non-destructive backup of Data/ and Reports/ into Backups/."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview files that would be backed up without copying anything.",
    )
    return parser.parse_args()


def configure_logger(log_file: Path) -> logging.Logger:
    logger = logging.getLogger("safe_backup")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def validate_source_directories(
    source_dirs: list[Path], project_root: Path
) -> list[Path]:
    files_to_backup: list[Path] = []

    for directory in source_dirs:
        resolved_dir = directory.resolve()
        if not resolved_dir.is_relative_to(project_root):
            raise ValueError(f"Directory escapes project root: {directory}")
        if not directory.exists():
            raise FileNotFoundError(f"Required source directory not found: {directory}")
        if not directory.is_dir():
            raise NotADirectoryError(f"Expected directory but found file: {directory}")

        for entry in sorted(directory.iterdir(), key=lambda p: p.name):
            if entry.is_file():
                files_to_backup.append(entry)

    return files_to_backup


def run_backup(dry_run: bool) -> int:
    project_root = Path.cwd().resolve()
    data_dir = Path("Data")
    reports_dir = Path("Reports")
    backups_dir = Path("Backups")
    logs_dir = Path("Logs")
    log_file = logs_dir / "backup.log"

    try:
        for target_dir in (backups_dir, logs_dir):
            if not target_dir.resolve().is_relative_to(project_root):
                print(
                    f"Error: Target directory escapes project root: {target_dir}",
                    file=sys.stderr,
                )
                return 1
            target_dir.mkdir(exist_ok=True)
    except (PermissionError, OSError) as exc:
        print(f"Error preparing Backups/Logs directories: {exc}", file=sys.stderr)
        return 1

    try:
        logger = configure_logger(log_file)
    except (PermissionError, OSError) as exc:
        print(f"Error opening log file {log_file}: {exc}", file=sys.stderr)
        return 1

    mode_label = "DRY-RUN" if dry_run else "ACTUAL BACKUP"
    run_timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info("=== Backup Run Started | Mode: %s | Timestamp: %s ===", mode_label, run_timestamp)

    print(f"=== Safe Backup Utility ({mode_label}) ===")
    print(f"Run Timestamp: {run_timestamp}")

    try:
        candidate_files = validate_source_directories([data_dir, reports_dir], project_root)
    except (FileNotFoundError, NotADirectoryError, PermissionError, ValueError, OSError) as exc:
        logger.error("Directory validation failed: %s", exc)
        logger.info("=== Backup Run Completed | Status: FAILED ===")
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    selected_list = [str(file_path) for file_path in candidate_files]
    logger.info("Selected files (%d): %s", len(selected_list), ", ".join(selected_list) or "None")

    print("\nFiles selected for backup:")
    if not candidate_files:
        print("  (No files found in Data/ or Reports/)")
    else:
        for src_file in candidate_files:
            print(f"  - {src_file}")

    copied_count = 0
    skipped_count = 0
    failed_count = 0

    print("\nProcessing:")
    for src_file in candidate_files:
        dest_file = backups_dir / src_file.name

        if not dest_file.resolve().is_relative_to(project_root):
            failed_count += 1
            msg = f"Destination path escapes project root: {dest_file}"
            logger.error("FAILED %s -> %s", src_file, msg)
            print(f"  [FAILED]  {src_file} ({msg})")
            continue

        if dry_run:
            if dest_file.exists():
                skipped_count += 1
                msg = f"Would skip existing backup file: {dest_file}"
                logger.info("DRY-RUN SKIP %s -> %s (already exists)", src_file, dest_file)
                print(f"  [DRY-RUN SKIP] {src_file} -> {dest_file} (already exists)")
            else:
                logger.info("DRY-RUN COPY %s -> %s", src_file, dest_file)
                print(f"  [DRY-RUN] Would copy {src_file} -> {dest_file}")
            continue

        if dest_file.exists():
            skipped_count += 1
            logger.warning(
                "SKIPPED %s -> %s (destination already exists; overwrite prohibited)",
                src_file,
                dest_file,
            )
            print(f"  [WARNING - SKIPPED] {dest_file} already exists; not overwriting.")
            continue

        try:
            shutil.copy2(src_file, dest_file)
            copied_count += 1
            logger.info("COPIED %s -> %s", src_file, dest_file)
            print(f"  [COPIED]  {src_file} -> {dest_file}")
        except PermissionError as exc:
            failed_count += 1
            logger.error("FAILED %s -> PermissionError: %s", src_file, exc)
            print(f"  [FAILED]  {src_file} (Permission denied: {exc})")
        except OSError as exc:
            failed_count += 1
            logger.error("FAILED %s -> OSError: %s", src_file, exc)
            print(f"  [FAILED]  {src_file} (OS error: {exc})")

    status_label = "COMPLETED WITH ERRORS" if failed_count > 0 else "SUCCESS"
    logger.info(
        "Summary | Copied: %d | Skipped: %d | Failed: %d | Status: %s",
        copied_count,
        skipped_count,
        failed_count,
        status_label,
    )
    logger.info("=== Backup Run Completed ===")

    print("\n--- Backup Summary ---")
    print(f"Mode    : {mode_label}")
    print(f"Copied  : {copied_count}")
    print(f"Skipped : {skipped_count}")
    print(f"Failed  : {failed_count}")
    print(f"Log File: {log_file}")

    return 1 if failed_count > 0 else 0


if __name__ == "__main__":
    arguments = parse_args()
    sys.exit(run_backup(dry_run=arguments.dry_run))
