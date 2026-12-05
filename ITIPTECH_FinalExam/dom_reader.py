import sys
from pathlib import Path
from xml.dom import minidom
from xml.parsers.expat import ExpatError

EXPECTED_NAMESPACE = "http://example.edu/ipt1"


def get_child_text_ns(parent_element: minidom.Element, tag_name: str) -> str:
    matches = parent_element.getElementsByTagNameNS(EXPECTED_NAMESPACE, tag_name)
    if not matches:
        return ""
    text_parts = [
        node.data
        for node in matches[0].childNodes
        if node.nodeType in (node.TEXT_NODE, node.CDATA_SECTION_NODE)
    ]
    return "".join(text_parts).strip()


def parse_students_dom(xml_path: Path) -> list[dict[str, str]]:
    with xml_path.open("rb") as xml_file:
        document = minidom.parse(xml_file)

    student_elements = document.getElementsByTagNameNS(EXPECTED_NAMESPACE, "student")
    records: list[dict[str, str]] = []

    for element in student_elements:
        records.append(
            {
                "id": element.getAttribute("id").strip(),
                "program": element.getAttribute("program").strip(),
                "name": get_child_text_ns(element, "name"),
                "grade": get_child_text_ns(element, "grade"),
            }
        )

    return records


def main() -> int:
    project_root = Path.cwd().resolve()
    xml_path = Path("Data") / "students.xml"

    try:
        if not xml_path.resolve().is_relative_to(project_root):
            print("Error: Target XML path escapes the project root directory.", file=sys.stderr)
            return 1

        students = parse_students_dom(xml_path)
    except FileNotFoundError:
        print(f"Error: Input file not found: {xml_path}", file=sys.stderr)
        return 1
    except PermissionError:
        print(f"Error: Permission denied while reading: {xml_path}", file=sys.stderr)
        return 1
    except ExpatError as exc:
        print(f"XML Parse Error in {xml_path}: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"OS Error reading {xml_path}: {exc}", file=sys.stderr)
        return 1

    print("=== Student Records (DOM Reader) ===")
    for student in students:
        print(
            f"Student ID: {student['id']} | "
            f"Name: {student['name']} | "
            f"Program: {student['program']} | "
            f"Grade: {student['grade']}"
        )

    print(f"\nTotal Processed Records: {len(students)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
