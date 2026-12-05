import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from lxml import etree

NAMESPACES = {"ns": "http://example.edu/ipt1"}


def format_student_line(student_el: etree._Element) -> str:
    student_id = student_el.get("id", "")
    program = student_el.get("program", "")
    name = student_el.xpath("string(ns:name)", namespaces=NAMESPACES).strip()
    grade = student_el.xpath("string(ns:grade)", namespaces=NAMESPACES).strip()
    return f"ID: {student_id} | Name: {name} | Program: {program} | Grade: {grade}"


def run_xpath_queries(xml_path: Path) -> None:
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    with xml_path.open("rb") as xml_file:
        tree = etree.parse(xml_file, parser)

    all_students = tree.xpath("/ns:students/ns:student", namespaces=NAMESPACES)
    print("1. All Student IDs and Names:")
    for student in all_students:
        student_id = student.xpath("string(@id)", namespaces=NAMESPACES)
        student_name = student.xpath("string(ns:name)", namespaces=NAMESPACES)
        print(f"   - {student_id}: {student_name}")

    bsit_students = tree.xpath(
        "/ns:students/ns:student[@program='BSIT']", namespaces=NAMESPACES
    )
    print(f"\n2. Students Enrolled in BSIT ({len(bsit_students)} students):")
    for student in bsit_students:
        print(f"   - {format_student_line(student)}")

    total_students = int(
        tree.xpath("count(/ns:students/ns:student)", namespaces=NAMESPACES)
    )
    print(f"\n3. Total Number of Students: {total_students}")

    top_students = tree.xpath(
        "/ns:students/ns:student[number(ns:grade) < 1.75]", namespaces=NAMESPACES
    )
    print(f"\n4. Students with Grade < 1.75 ({len(top_students)} students):")
    for student in top_students:
        print(f"   - {format_student_line(student)}")

    if total_students == 0:
        print("\n5. Average Grade: N/A (no student records found)")
        return

    avg_raw = tree.xpath(
        "sum(/ns:students/ns:student/ns:grade) div count(/ns:students/ns:student)",
        namespaces=NAMESPACES,
    )
    avg_rounded = Decimal(str(avg_raw)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    print(f"\n5. Average Grade of All Students: {avg_rounded} (exact: {avg_raw})")


def main() -> int:
    project_root = Path.cwd().resolve()
    xml_path = Path("Data") / "students.xml"

    try:
        if not xml_path.resolve().is_relative_to(project_root):
            print("Error: Target XML path escapes the project root directory.", file=sys.stderr)
            return 1

        print("=== XPath Student Academic Report ===")
        run_xpath_queries(xml_path)
    except FileNotFoundError:
        print(f"Error: Input file not found: {xml_path}", file=sys.stderr)
        return 1
    except PermissionError:
        print(f"Error: Permission denied while reading: {xml_path}", file=sys.stderr)
        return 1
    except etree.XMLSyntaxError as exc:
        print(f"XML Syntax Error in {xml_path}: {exc}", file=sys.stderr)
        return 1
    except etree.XPathEvalError as exc:
        print(f"XPath Evaluation Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"OS Error reading {xml_path}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
