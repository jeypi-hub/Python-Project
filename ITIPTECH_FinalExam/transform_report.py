import sys
from pathlib import Path
from lxml import etree


def transform_students_report(xml_path: Path, xsl_path: Path, output_path: Path) -> None:
    parser = etree.XMLParser(resolve_entities=False, no_network=True)

    with xml_path.open("rb") as xml_file:
        xml_doc = etree.parse(xml_file, parser)

    with xsl_path.open("rb") as xsl_file:
        xsl_doc = etree.parse(xsl_file, parser)

    transform = etree.XSLT(xsl_doc)
    html_result = transform(xml_doc)

    output_path.parent.mkdir(exist_ok=True)
    with output_path.open("wb") as out_file:
        out_file.write(bytes(html_result))


def main() -> int:
    project_root = Path.cwd().resolve()
    xml_path = Path("Data") / "students.xml"
    xsl_path = Path("Reports") / "students.xsl"
    output_path = Path("Reports") / "students.html"

    try:
        for rel_path in (xml_path, xsl_path, output_path):
            if not rel_path.resolve().is_relative_to(project_root):
                print(
                    f"Error: Path '{rel_path}' escapes the project root directory.",
                    file=sys.stderr,
                )
                return 1

        transform_students_report(xml_path, xsl_path, output_path)
    except FileNotFoundError as exc:
        print(f"Error: Required file not found: {exc.filename or exc}", file=sys.stderr)
        return 1
    except PermissionError as exc:
        print(f"Error: Permission denied: {exc.filename or exc}", file=sys.stderr)
        return 1
    except etree.XMLSyntaxError as exc:
        print(f"XML/XSL Syntax Error: {exc}", file=sys.stderr)
        return 1
    except etree.XSLTParseError as exc:
        print(f"XSLT Stylesheet Parse Error: {exc}", file=sys.stderr)
        return 1
    except etree.XSLTApplyError as exc:
        print(f"XSLT Transformation Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"OS Error during transformation: {exc}", file=sys.stderr)
        return 1

    print(f"Successfully generated HTML report: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
