

from __future__ import annotations

import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Callable
from xml.sax.saxutils import escape, quoteattr

EXPECTED_NAMESPACE = "http://example.edu/ipt1"
ROOT_TAG = f"{{{EXPECTED_NAMESPACE}}}students"
STUDENT_TAG = f"{{{EXPECTED_NAMESPACE}}}student"
CLOSING_TAG = "</students>"

ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
GRADE_MIN = Decimal("1.00")
GRADE_MAX = Decimal("5.00")
MAX_TEXT_LENGTH = 120


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Append one new student to Data/students.xml. This is the only script "
            "that writes the data file; omit an option to be prompted for it."
        )
    )
    parser.add_argument(
        "--id", dest="student_id", metavar="ID", help='student ID, e.g. "2026-007"'
    )
    parser.add_argument(
        "--name", metavar="NAME", help='student name, e.g. "Carlo Bautista"'
    )
    parser.add_argument(
        "--program", metavar="PROGRAM", help='program code, e.g. "BSIT"'
    )
    parser.add_argument(
        "--grade", metavar="GRADE", help='grade, e.g. "1.50" (1.00 - 5.00 scale)'
    )
    return parser.parse_args()


def read_document(xml_path: Path) -> str:
    try:
        return xml_path.read_bytes().decode("utf-8")
    except FileNotFoundError as exc:
        raise ValueError(f"Input file not found: {xml_path}") from exc
    except PermissionError as exc:
        raise ValueError(f"Permission denied while reading: {xml_path}") from exc
    except UnicodeDecodeError as exc:
        raise ValueError(f"{xml_path} is not valid UTF-8 text: {exc}") from exc


def parse_students(text: str, label: str) -> ET.Element:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        line, column = exc.position
        raise ValueError(
            f"{label} is not well-formed XML (line {line}, column {column}): {exc}"
        ) from exc

    if root.tag != ROOT_TAG:
        raise ValueError(
            f'{label} does not use <students xmlns="{EXPECTED_NAMESPACE}"> '
            f"(found <{root.tag}>)."
        )

    unexpected = [child.tag for child in root if child.tag != STUDENT_TAG]
    if unexpected:
        raise ValueError(
            f"{label} contains unexpected element(s) inside <students>: "
            + ", ".join(unexpected)
        )

    return root


def existing_ids(root: ET.Element) -> list[str]:
    return [(student.get("id") or "").strip() for student in root.findall(STUDENT_TAG)]


def normalise_text(label: str, raw: str) -> str:
    value = raw.strip()
    if not value:
        raise ValueError(f"{label} cannot be empty.")
    if len(value) > MAX_TEXT_LENGTH:
        raise ValueError(f"{label} is too long ({MAX_TEXT_LENGTH} characters maximum).")
    if any(char in value for char in "\r\n\t"):
        raise ValueError(f"{label} must be one line, without tabs or line breaks.")
    return value


def normalise_student_id(raw: str, known_ids: list[str]) -> str:
    value = raw.strip()
    if not value:
        raise ValueError("Student ID cannot be empty.")
    if not ID_PATTERN.fullmatch(value):
        raise ValueError(
            "Student ID may only use letters, digits, dots, hyphens or underscores, "
            'e.g. "2026-007".'
        )
    if any(value.casefold() == known.casefold() for known in known_ids):
        raise ValueError(
            f'Student ID "{value}" already exists in Data/students.xml '
            "(IDs are compared case-insensitively)."
        )
    return value


def normalise_grade(raw: str) -> str:
    text = raw.strip()
    if not text:
        raise ValueError("Grade cannot be empty.")
    if "," in text:
        raise ValueError("Grade must use a dot, not a comma (write 1.50, not 1,50).")
    if "e" in text.lower():
        raise ValueError(f'Grade "{text}" must be written as a decimal, e.g. 1.50.')
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f'Grade "{text}" is not a number (use e.g. 1.50).') from exc
    if not value.is_finite():
        raise ValueError(f'Grade "{text}" is not a finite number.')
    if -value.as_tuple().exponent > 2:
        raise ValueError(f'Grade "{text}" has more than two decimal places.')
    if not GRADE_MIN <= value <= GRADE_MAX:
        raise ValueError(
            f'Grade "{text}" is outside the 1.00 - 5.00 scale used by the records.'
        )
    return format(value.quantize(Decimal("0.01")), "f")


def read_field(
    flag: str, label: str, raw: str | None, normalise: Callable[[str], str]
) -> str:
    if raw is not None:
        return normalise(raw)
    if not sys.stdin.isatty():
        raise ValueError(
            f"{label} is required when not running interactively (pass {flag})."
        )
    while True:
        try:
            return normalise(input(f"{label}: "))
        except ValueError as exc:
            print(f"  {exc}")


def ask_again() -> bool:
    while True:
        try:
            answer = input("Do you want to add another student? (y/n): ")
        except (EOFError, KeyboardInterrupt):
            print()
            return False
        choice = answer.strip().lower()
        if choice in {"y", "yes"}:
            return True
        if choice in {"n", "no", ""}:
            return False
        print("  Please answer y (add another) or n (finish).")


def render_student_block(values: dict[str, str], newline: str) -> str:
    return (
        "    <student id="
        + quoteattr(values["id"])
        + " program="
        + quoteattr(values["program"])
        + ">"
        + newline
        + "        <name>"
        + escape(values["name"])
        + "</name><grade>"
        + escape(values["grade"])
        + "</grade>"
        + newline
        + "    </student>"
        + newline
    )


def build_updated_document(
    text: str, values: dict[str, str], newline: str, previous_count: int
) -> str:
    index = text.rfind(CLOSING_TAG)
    if index == -1:
        raise ValueError(f'Data/students.xml has no closing "{CLOSING_TAG}" tag.')
    if text[index + len(CLOSING_TAG):].strip():
        raise ValueError(f'Unexpected text after "{CLOSING_TAG}" in Data/students.xml.')
    if text[:index] and not text[:index].endswith(("\n", "\r")):
        raise ValueError(
            f'Unexpected layout before "{CLOSING_TAG}" in Data/students.xml.'
        )

    candidate = text[:index] + render_student_block(values, newline) + text[index:]

    try:
        new_root = ET.fromstring(candidate)
    except ET.ParseError as exc:
        line, column = exc.position
        raise ValueError(
            f"The new record would break the XML (line {line}, column {column}): {exc}"
        ) from exc

    records = new_root.findall(STUDENT_TAG)
    if len(records) != previous_count + 1:
        raise ValueError(
            "Verification failed: expected "
            f"{previous_count + 1} student records, found {len(records)}."
        )

    last = records[-1]
    name_element = last.find(f"{{{EXPECTED_NAMESPACE}}}name")
    grade_element = last.find(f"{{{EXPECTED_NAMESPACE}}}grade")
    actual = (
        (last.get("id") or "").strip(),
        (last.get("program") or "").strip(),
        (name_element.text or "").strip() if name_element is not None else "",
        (grade_element.text or "").strip() if grade_element is not None else "",
    )
    expected = (values["id"], values["program"], values["name"], values["grade"])
    if actual != expected:
        raise ValueError(
            "Verification failed: the appended record does not read back as entered."
        )

    return candidate


def write_document(xml_path: Path, content: str) -> None:
    temp_path = xml_path.with_name(xml_path.name + ".tmp")
    try:
        temp_path.write_bytes(content.encode("utf-8"))
        os.replace(temp_path, xml_path)
    except PermissionError as exc:
        raise ValueError(f"Permission denied while writing: {xml_path}") from exc
    except OSError as exc:
        raise ValueError(f"Could not write {xml_path}: {exc}") from exc
    finally:
        try:
            if temp_path.exists():
                temp_path.unlink()
        except OSError:
            pass


def main() -> int:
    project_root = Path.cwd().resolve()
    xml_path = Path("Data") / "students.xml"

    try:
        if not xml_path.resolve().is_relative_to(project_root):
            print(
                "Error: Target XML path escapes the project root directory.",
                file=sys.stderr,
            )
            return 1

        arguments = parse_args()
        can_repeat = sys.stdin.isatty() and all(
            value is None
            for value in (
                arguments.student_id,
                arguments.name,
                arguments.program,
                arguments.grade,
            )
        )

        while True:
            text = read_document(xml_path)
            root = parse_students(text, str(xml_path))
            known_ids = existing_ids(root)
            if any(not known_id for known_id in known_ids):
                raise ValueError(
                    'Data/students.xml contains a student without an "id" attribute.'
                )

            student_id = read_field(
                "--id",
                "Student ID",
                arguments.student_id,
                lambda raw: normalise_student_id(raw, known_ids),
            )
            name = read_field(
                "--name",
                "Student name",
                arguments.name,
                lambda raw: normalise_text("Student name", raw),
            )
            program = read_field(
                "--program",
                "Program",
                arguments.program,
                lambda raw: normalise_text("Program", raw),
            )
            grade = read_field("--grade", "Grade", arguments.grade, normalise_grade)

            values = {
                "id": student_id,
                "name": name,
                "program": program,
                "grade": grade,
            }
            newline = "\r\n" if "\r\n" in text else "\n"
            candidate = build_updated_document(text, values, newline, len(known_ids))
            write_document(xml_path, candidate)

            print(f"\nAppended student {student_id}: {name} ({program}, grade {grade})")
            print(f"Total student records: {len(known_ids) + 1}")

            if not can_repeat or not ask_again():
                break
    except (ValueError, EOFError, KeyboardInterrupt) as exc:
        if isinstance(exc, (EOFError, KeyboardInterrupt)):
            print("\nCancelled - no further changes were written.", file=sys.stderr)
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("\nData/students.xml was the only file changed; the six exam scripts only read it.")
    print("Next: run `make` (or transform_report.py) to refresh Reports/students.html.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
