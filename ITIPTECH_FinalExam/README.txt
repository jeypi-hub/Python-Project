================================================================================
INTEGRATED PYTHON STUDENT RECORDS PROCESSING AND BACKUP SYSTEM
================================================================================

1. PROJECT OVERVIEW
--------------------------------------------------------------------------------
This Python 3 project demonstrates safe, namespace-aware XML processing (SAX,
DOM, XPath, and XSLT 1.0) combined with an interactive HTML5 browser report
(live search bar + pagination), append-only student entry, and non-destructive
file backup with audit logging.

All XML parsers, XPath queries, and XSLT templates operate strictly on the
default namespace:

    http://example.edu/ipt1

Safety & Non-Destructive Guarantees:
- All paths are resolved relative to the project root using pathlib.
- Data/students.xml is strictly read-only for the six core scripts
  (system_info.py, sax_reader.py, dom_reader.py, xpath_report.py,
  transform_report.py, and safe_backup.py). Only add_student.py writes to it,
  and it only appends validated new records atomically.
- Backups/ never overwrites existing files (duplicates are skipped and logged).
- No delete/remove operations on student/backup data, no hardcoded credentials,
  and no elevated/admin privileges required.

2. DIRECTORY STRUCTURE
--------------------------------------------------------------------------------
ITIPTECH_FinalExam/
├── Data/
│   └── students.xml           (source student records in XML format)
├── Reports/
│   ├── students.xsl           (XSLT 1.0 stylesheet with search & pagination UI)
│   └── students.html          (generated HTML5 report opened in browser)
├── Backups/                   (non-destructive backup destination)
├── Logs/
│   └── backup.log             (append-only audit log for safe_backup.py)
├── Screenshots/               (terminal, browser, and Task Scheduler captures)
├── requirements.txt           (lxml dependency pin)
├── Makefile                   (automation targets for setup, running, and backup)
├── system_info.py             (environment and directory verification)
├── sax_reader.py              (event-driven SAX parser with character buffer)
├── dom_reader.py              (DOM tree parser using getElementsByTagNameNS)
├── xpath_report.py            (XPath queries & grade statistics via lxml)
├── transform_report.py        (XSLT 1.0 -> HTML5 report generator)
├── safe_backup.py             (dry-run & non-destructive backup + logging)
├── add_student.py             (validated append-only student record writer)
├── test_record.txt            (11-case practical exam verification table)
└── README.txt                 (this guide)

3. HOW IT WORKS (SYSTEM ARCHITECTURE & DATA FLOW)
--------------------------------------------------------------------------------
  Data/students.xml ──► sax_reader.py        (streaming SAX ContentHandler)
                    ──► dom_reader.py        (in-memory minidom namespace query)
                    ──► xpath_report.py      (lxml XPath filtering & average)
                    ──► transform_report.py  + Reports/students.xsl
                                                └──► Reports/students.html
                                                     (browser search + pagination)
  Data/ + Reports/  ──► safe_backup.py       ──► Backups/ + Logs/backup.log
  User Input / CLI  ──► add_student.py       ──► appends safely to Data/students.xml

Component Breakdown:
- system_info.py:
  Inspects OS name, release/version, machine architecture, Python version,
  active user, and current working directory. Verifies Data/, Data/students.xml,
  Reports/, Backups/, and Logs/, automatically creating Reports/ if missing.

- sax_reader.py:
  Uses xml.sax with feature_namespaces=True and a custom StudentSAXHandler
  (subclassing xml.sax.ContentHandler). Validates that every element uses the
  http://example.edu/ipt1 namespace, captures id and program attributes on
  <student>, accumulates text chunks safely in a character buffer inside
  characters(), and flushes <name> and <grade> values inside endElement().

- dom_reader.py:
  Loads the entire XML tree via xml.dom.minidom and traverses records using
  getElementsByTagNameNS("http://example.edu/ipt1", ...), printing every student
  and the total processed record count.

- xpath_report.py:
  Parses Data/students.xml with lxml.etree (network/entity resolution disabled)
  and evaluates five XPath 1.0 expressions under {"ns": "http://example.edu/ipt1"}:
  (1) all student IDs and names, (2) BSIT enrollees, (3) total student count,
  (4) students with numeric grade < 1.75, and (5) average grade formatted to
  two decimal places using Decimal ROUND_HALF_UP.

- Reports/students.xsl & transform_report.py:
  transform_report.py loads Data/students.xml and Reports/students.xsl through
  lxml.etree.XSLT and writes Reports/students.html. The generated HTML5 page
  embeds client-side JavaScript providing:
  * Real-time Search Bar: filters rows across Student ID, Name, Program, and
    Grade as you type, with a Clear button and live match counter.
  * Table Pagination: displays 10, 25, 50, 100, or All rows per page with
    Prev/Next navigation, smart page buttons, and "Showing X-Y of Z records".

- safe_backup.py:
  Validates Data/ and Reports/ directories inside the project root and gathers
  all regular files. With --dry-run, previews planned actions without copying.
  In actual mode, copies files to Backups/ via shutil.copy2() while checking if
  each destination filename already exists—existing files are skipped with a
  warning instead of overwritten. Every run appends timestamps, mode, selected
  files, results, and status to Logs/backup.log.

- add_student.py:
  Interactive or CLI-driven helper that validates new ID uniqueness
  (case-insensitive), single-line text safety, and 1.00-5.00 numeric grades,
  builds the updated XML in memory, re-parses it to verify well-formedness,
  and atomically replaces Data/students.xml via a temporary file.

4. HOW TO USE (SETUP & EXECUTION)
--------------------------------------------------------------------------------
Prerequisites:
- Python 3.10 or newer (sax_reader.py and other scripts use PEP 604 "X | None"
  union type syntax, which requires Python 3.10+).
- lxml (pinned in requirements.txt).

Step 1 — Create Virtual Environment & Install Dependency:
  Run from inside the ITIPTECH_FinalExam/ directory:

  Windows (PowerShell / CMD):
    py -3 -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

  macOS / Linux:
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

  (Alternatively, if using make: `make setup`)

Step 2 — Run Using the Makefile (Shortcut):
  make            Runs system_info, sax_reader, dom_reader, xpath_report,
                  transform_report, and safe_backup --dry-run in order
  make open       Regenerates Reports/students.html and opens it in a browser
  make add        Appends one or more student records interactively
  make copy       Runs actual backup (safe_backup.py) into Backups/
  make hash       Prints SHA-256 checksums for sources and Backups/
  make log        Displays the last 40 lines of Logs/backup.log
  make help       Lists all Makefile targets
  Windows:        make PY="py -3"

Step 3 — Run Individual Python Scripts Manually:
  Always run commands from inside ITIPTECH_FinalExam/ (use `py -3` on Windows
  or `python3` on macOS/Linux):

  1) System & Path Verification:
     python3 system_info.py

  2) SAX XML Parsing:
     python3 sax_reader.py

  3) DOM XML Parsing:
     python3 dom_reader.py

  4) XPath Queries & Grade Statistics:
     python3 xpath_report.py

  5) Generate HTML5 Report (with Search Bar & Pagination):
     python3 transform_report.py

  6) Open the Report in Your Browser:
     Open Reports/students.html in any browser (or run `make open`):
     - Type in the search box to filter by ID, Name, Program, or Grade.
     - Click "Clear" to reset the filter.
     - Use the "Rows per page" dropdown (10 / 25 / 50 / 100 / All) and
       Prev / page numbers / Next buttons to navigate pages.

  7) Safe Backup — Dry-Run Preview (copies nothing):
     python3 safe_backup.py --dry-run

  8) Safe Backup — Actual Copy (preserves metadata via shutil.copy2):
     python3 safe_backup.py

  9) Duplicate Protection Check (re-run step 8):
     python3 safe_backup.py
     (Existing files in Backups/ are skipped and logged as WARNING.)

  10) Add a New Student Record:
     Interactive mode:
       python3 add_student.py
     Command-line mode:
       python3 add_student.py --id 2026-999 --name "Carlo Bautista" --program BSIT --grade 1.50
     After adding a student, run `python3 transform_report.py` (or `make open`)
     to refresh Reports/students.html.

  11) Backup Integrity Verification (SHA-256 & File Size):
     macOS / Linux:
       shasum -a 256 Data/students.xml Reports/students.xsl Reports/students.html Backups/*
       ls -l Data/students.xml Reports/students.xsl Reports/students.html Backups/

     Windows PowerShell:
       Get-FileHash -Algorithm SHA256 Data\students.xml, Reports\students.xsl, Reports\students.html, Backups\*
       Get-ChildItem Data\students.xml, Reports\students.xsl, Reports\students.html, Backups\* | Select-Object Name, Length

5. WINDOWS TASK SCHEDULER CONFIGURATION (ITIPTECH_Practical_Backup_Demo)
--------------------------------------------------------------------------------
To schedule automated non-destructive backups without elevated privileges:

  1) Open Windows Task Scheduler (taskschd.msc) and click "Create Task...".
  2) General Tab:
     - Name: ITIPTECH_Practical_Backup_Demo
     - Description: Automated non-destructive backup demo for Student Records System.
     - Security options: Select "Run only when user is logged on".
     - Leave "Run with highest privileges" UNCHECKED.
  3) Triggers Tab:
     - Click "New..." and configure a schedule (e.g., Daily or One time).
     - Ensure "Enabled" is checked.
  4) Actions Tab:
     - Action: Start a program
     - Program/script: C:\Path\To\ITIPTECH_FinalExam\.venv\Scripts\python.exe
     - Add arguments (Dry-Run Demo):   safe_backup.py --dry-run
     - Add arguments (Actual Backup):  safe_backup.py
     - Start in (REQUIRED):            C:\Path\To\ITIPTECH_FinalExam
  5) Click OK, right-click "ITIPTECH_Practical_Backup_Demo" -> "Run" to test,
     and confirm new log entries in Logs\backup.log.

6. COPYING THE PROJECT TO ANOTHER COMPUTER
--------------------------------------------------------------------------------
  1) Copy ITIPTECH_FinalExam/ including Data/, Reports/, Backups/, Logs/, and
     all .py files. Skip .venv/, .vscode/, and __pycache__/ folders.
  2) Install Python 3.10+ on the target machine and recreate .venv:
       Windows:        py -3 -m venv .venv && .venv\Scripts\activate
       macOS / Linux:  python3 -m venv .venv && source .venv/bin/activate
       Then install:   pip install -r requirements.txt
  3) Always execute scripts from inside ITIPTECH_FinalExam/ so relative paths
     resolve cleanly inside the project root.
================================================================================
