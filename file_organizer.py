import argparse
import datetime
import os
import shutil
import sys

# Default custom extension mapping rule
DEFAULT_RULES = {
    ".pdf": "Documents",
    ".docx": "Documents",
    ".doc": "Documents",
    ".txt": "Documents",
    ".png": "Images",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".gif": "Images",
    ".mp3": "Audio",
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".zip": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
}


def log_action(log_file, message, dry_run=False):
    """Logs the message with a timestamp to both console and log file."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prefix = "[DRY-RUN] " if dry_run else ""
    full_message = f"[{timestamp}] {prefix}{message}"

    print(full_message)

    # In a real run, we append to the log file
    if log_file:
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(full_message + "\n")
        except Exception as e:
            print(f"Failed to write to log file: {e}", file=sys.stderr)


def get_dest_by_date(file_path):
    """Returns a folder path based on the file's modification year and month."""
    stat = os.stat(file_path)
    mod_time = datetime.datetime.fromtimestamp(stat.st_mtime)
    # Formats folder name as 'YYYY-MM' (e.g., '2026-06')
    return mod_time.strftime("%Y-%m")


def get_dest_by_name(filename):
    """Returns a folder name based on the first letter of the file."""
    first_char = filename[0].upper()
    if first_char.isalpha():
        return first_char
    else:
        return "Numerical_or_Special"


def organize_directory(target_dir, mode, dry_run, log_file):
    """Iterates through files and organizes them based on selected criteria."""
    if not os.path.exists(target_dir):
        print(f"[Error] Target directory '{target_dir}' does not exist.")
        return

    log_action(
        log_file,
        f"Starting file organization in '{target_dir}' using mode: '{mode}'",
        dry_run,
    )

    # Read items in target directory
    try:
        items = os.listdir(target_dir)
    except Exception as e:
        print(f"[Error] Could not read directory: {e}")
        return

    moved_count = 0

    for item in items:
        source_path = os.path.join(target_dir, item)

        # Skip directories to avoid accidental infinite recursive grouping
        if os.path.isdir(source_path):
            continue

        # Ignore the script itself and the log file
        if item in ["file_organizer.py", "organizer.log", "run.bat", "run.sh"]:
            continue

        filename, extension = os.path.splitext(item)
        extension = extension.lower()

        # Determine the target subfolder name based on chosen strategy
        subfolder_name = "Others"

        if mode == "type":
            # Apply custom rules dictionary
            subfolder_name = DEFAULT_RULES.get(extension, "Others")
        elif mode == "date":
            subfolder_name = get_dest_by_date(source_path)
        elif mode == "name":
            subfolder_name = get_dest_by_name(item)

        dest_dir = os.path.join(target_dir, subfolder_name)
        dest_path = os.path.join(dest_dir, item)

        # Action handling logic
        log_action(log_file, f"Moving '{item}' -> '{subfolder_name}/'", dry_run)

        if not dry_run:
            try:
                # Create the target directory if it doesn't exist
                if not os.path.exists(dest_dir):
                    os.makedirs(dest_dir)

                # Resolve file conflicts if target filename already exists
                if os.path.exists(dest_path):
                    base, ext = os.path.splitext(item)
                    dest_path = os.path.join(
                        dest_dir, f"{base}_{int(time.time())}{ext}"
                    )

                shutil.move(source_path, dest_path)
                moved_count += 1
            except Exception as e:
                log_action(log_file, f"[Error] Failed to move '{item}': {e}")

    log_action(
        log_file,
        f"Finished organization pass. Total files moved: {moved_count}",
        dry_run,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Organize a directory of messy files cleanly."
    )
    parser.add_argument(
        "-d",
        "--directory",
        default=".",
        help="The target directory path to clean up (default: current directory)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["type", "date", "name"],
        default="type",
        help="Organization criterion: by file type, modification date, or starting name character (default: type)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the organization process showing what would change without modifying anything",
    )
    parser.add_argument(
        "-l",
        "--log",
        default="organizer.log",
        help="Log file path to write history records into (default: organizer.log)",
    )

    args = parser.parse_args()

    # If it's a dry run, we explicitly skip recording to log file write workflows
    active_log = None if args.dry_run else args.log

    organize_directory(args.directory, args.mode, args.dry_run, active_log)


if __name__ == "__main__":
    import time

    main()