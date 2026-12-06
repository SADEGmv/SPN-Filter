import os
import re
import sys
import tempfile
import unicodedata
from contextlib import contextmanager
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl


OUTPUT = Path("phone_numbers.txt")
OUTPUT_ROW = re.compile(
    r"([1-9][0-9]*)\. ([^\s-]{3}-[^\s-]{3}-[^\s-]{4}) \(entry count: ([1-9][0-9]*)\)"
)


def format_phone_number(value):
    digits = []
    for character in value:
        if character.isdigit():
            digits.append(str(unicodedata.digit(character)))
        elif not (character.isspace() or character in "-()"):
            return None

    if len(digits) != 10:
        return None
    number = "".join(digits)
    return f"{number[:3]}-{number[3:6]}-{number[6:]}"


@contextmanager
def lock_output(path):
    # Keep one lock file in place so competing runs always lock the same file.
    with path.with_suffix(".lock").open("a+b") as lock:
        if os.name == "nt":
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        yield


def load_numbers(path):
    numbers = {}
    seen_ids = set()
    try:
        saved = path.open(encoding="utf-8-sig")
    except FileNotFoundError:
        return numbers, 1

    with saved:
        for line_number, line in enumerate(saved, start=1):
            row = OUTPUT_ROW.fullmatch(line.rstrip("\n"))
            if not row:
                raise ValueError(f"unrecognized saved entry on line {line_number}")

            saved_id, written_number, saved_count = row.groups()
            entry_id = int(saved_id)
            count = int(saved_count)
            if not written_number.replace("-", "").isdigit() or entry_id in seen_ids:
                raise ValueError(f"invalid or repeated saved entry on line {line_number}")
            seen_ids.add(entry_id)

            number = format_phone_number(written_number)
            # Earlier versions could store different digit scripts as separate entries.
            entry = numbers.setdefault(number, {"id": entry_id, "count": 0})
            entry["id"] = min(entry["id"], entry_id)
            entry["count"] += count

    return numbers, max(seen_ids, default=0) + 1


def save_numbers_to_file(path, numbers):
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.stem}.", suffix=".tmp", delete=False,
        ) as output:
            temporary_path = Path(output.name)
            for number, entry in sorted(numbers.items(), key=lambda item: item[1]["id"]):
                output.write(f"{entry['id']}. {number} (entry count: {entry['count']})\n")
            output.flush()
            os.fsync(output.fileno())

        temporary_path.replace(path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def record_number(path, number):
    with lock_output(path):
        numbers, next_id = load_numbers(path)
        entry = numbers.setdefault(number, {"id": next_id, "count": 0})
        entry["count"] += 1
        save_numbers_to_file(path, numbers)
    return entry


def main():
    while True:
        try:
            value = input("Please enter your phone number or 'exit' to exit: ")
        except EOFError:
            return 0
        except KeyboardInterrupt:
            print()
            return 130

        if value.strip().lower() == "exit":
            return 0

        number = format_phone_number(value)
        if number is None:
            print("Enter a 10-digit phone number using only digits, spaces, hyphens or parentheses.")
            continue

        try:
            entry = record_number(OUTPUT, number)
        except (OSError, ValueError) as error:
            print(f"Could not update {OUTPUT}: {error}", file=sys.stderr)
            return 1

        if entry["count"] == 1:
            print(f"The phone number has been successfully saved with ID {entry['id']}.")
        else:
            print(f"This phone number has been entered {entry['count']} times.")


if __name__ == "__main__":
    sys.exit(main())
