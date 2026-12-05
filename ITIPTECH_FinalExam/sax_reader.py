
import sys
import xml.sax
import xml.sax.handler
from pathlib import Path

EXPECTED_NAMESPACE = "http://example.edu/ipt1"


class StudentSAXHandler(xml.sax.ContentHandler):

    def __init__(self) -> None:
        super().__init__()
        self.students: list[dict[str, str]] = []
        self._current_student: dict[str, str] | None = None
        self._active_tag: str | None = None
        self._char_buffer: list[str] = []

    def startElementNS(self, name: tuple[str | None, str], qname: str | None, attrs) -> None:
        uri, localname = name
        if uri != EXPECTED_NAMESPACE:
            actual_namespace = uri if uri is not None else "(no namespace)"
            raise xml.sax.SAXException(
                f"Unexpected XML namespace '{actual_namespace}'. "
                f"Expected '{EXPECTED_NAMESPACE}'."
            )

        attr_map: dict[str, str] = {}
        for (_, attr_local), value in attrs.items():
            attr_map[attr_local] = value

        self.startElement(localname, attr_map)

    def startElement(self, name: str, attrs) -> None:
        self._char_buffer.clear()

        if name == "student":
            self._current_student = {
                "id": attrs.get("id", "").strip(),
                "program": attrs.get("program", "").strip(),
                "name": "",
                "grade": "",
            }
            self._active_tag = None
        elif name in ("name", "grade") and self._current_student is not None:
            self._active_tag = name
        else:
            self._active_tag = None

    def characters(self, content: str) -> None:
        if self._active_tag in ("name", "grade"):
            self._char_buffer.append(content)

    def endElementNS(self, name: tuple[str | None, str], qname: str | None) -> None:
        _, localname = name
        self.endElement(localname)

    def endElement(self, name: str) -> None:
        if name in ("name", "grade") and self._current_student is not None:
            self._current_student[name] = "".join(self._char_buffer).strip()
            self._char_buffer.clear()
            self._active_tag = None
        elif name == "student" and self._current_student is not None:
            self.students.append(self._current_student)
            self._current_student = None


def parse_students_sax(xml_path: Path) -> list[dict[str, str]]:
    handler = StudentSAXHandler()
    parser = xml.sax.make_parser()
    parser.setFeature(xml.sax.handler.feature_namespaces, True)
    parser.setContentHandler(handler)

    with xml_path.open("rb") as xml_file:
        parser.parse(xml_file)

    return handler.students


def main() -> int:
    project_root = Path.cwd().resolve()
    xml_path = Path("Data") / "students.xml"

    try:
        resolved_xml = xml_path.resolve()
        if not resolved_xml.is_relative_to(project_root):
            print("Error: Target XML path escapes the project root directory.", file=sys.stderr)
            return 1

        students = parse_students_sax(xml_path)
    except FileNotFoundError:
        print(f"Error: Input file not found: {xml_path}", file=sys.stderr)
        return 1
    except PermissionError:
        print(f"Error: Permission denied while reading: {xml_path}", file=sys.stderr)
        return 1
    except xml.sax.SAXParseException as exc:
        print(
            f"XML Parse Error in {xml_path} (line {exc.getLineNumber()}, col {exc.getColumnNumber()}): {exc.getMessage()}",
            file=sys.stderr,
        )
        return 1
    except xml.sax.SAXException as exc:
        print(f"SAX Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"OS Error reading {xml_path}: {exc}", file=sys.stderr)
        return 1

    print("=== Student Records (SAX Reader) ===")
    for student in students:
        print(
            f"Student ID: {student['id']} | "
            f"Name: {student['name']} | "
            f"Program: {student['program']} | "
            f"Grade: {student['grade']}"
        )

    print(f"\nTotal Records Parsed: {len(students)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
