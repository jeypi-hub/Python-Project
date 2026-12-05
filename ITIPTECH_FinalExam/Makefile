.DEFAULT_GOAL := all
PY ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; \
	elif [ -x .venv/Scripts/python.exe ]; then echo .venv/Scripts/python.exe; \
	else echo python3; fi)

BASE ?= python3
VPY = $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; \
	elif [ -x .venv/Scripts/python.exe ]; then echo .venv/Scripts/python.exe; \
	else echo .venv/bin/python; fi)

.PHONY: all check setup add info sax dom xpath report open dry copy hash log help

all: check info sax dom xpath report dry
	@echo
	@echo "All six scripts finished (backup was a dry-run). 'make copy' performs the real backup."

check:
	@$(PY) -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" \
	  && echo "check: Python $$($(PY) -c 'import platform; print(platform.python_version())') - OK, 3.10 or newer" \
	  || { echo "check: $$($(PY) -V 2>&1) is older than 3.10, which sax_reader.py requires."; \
	       echo "       Fix: make setup BASE=/path/to/python3.12   (or: make PY=/path/to/python3.12)"; exit 1; }
	@$(PY) -c "import lxml.etree" 2>/dev/null \
	  && echo "check: lxml imports for $$($(PY) -c 'import sys; print(sys.executable)') - OK" \
	  || { echo "check: lxml is missing for $$($(PY) -c 'import sys; print(sys.executable)')."; \
	       echo "       Fix: make setup   (creates .venv and installs requirements.txt)"; exit 1; }
	@echo "check: environment ready"

setup:
	@echo "setup: base interpreter $$($(BASE) -V 2>&1)"
	@$(BASE) -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" \
	  || { echo "setup: $$($(BASE) -V 2>&1) is older than 3.10."; \
	       echo "       Pick a newer interpreter, for example: make setup BASE=/usr/local/bin/python3"; exit 1; }
	@$(BASE) -m venv .venv && echo "setup: created .venv"
	@$(VPY) -m pip install --quiet --upgrade pip 2>/dev/null || true
	@$(VPY) -m pip install --quiet -r requirements.txt && echo "setup: installed requirements.txt"
	@echo "setup: done - $$($(VPY) -V 2>&1) with lxml $$($(VPY) -c 'import lxml.etree as e; print(e.__version__)' 2>/dev/null)"
	@echo "setup: now run make"

info:
	@$(PY) system_info.py

sax:
	@$(PY) sax_reader.py

dom:
	@$(PY) dom_reader.py

xpath:
	@$(PY) xpath_report.py

report:
	@$(PY) transform_report.py

open: report
	@if command -v open >/dev/null 2>&1; then open "$(CURDIR)/Reports/students.html"; \
	elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$(CURDIR)/Reports/students.html"; \
	elif command -v explorer.exe >/dev/null 2>&1; then explorer.exe "$(CURDIR)/Reports/students.html"; \
	else echo "open: no browser launcher found - open $(CURDIR)/Reports/students.html manually"; exit 1; fi

add:
	@$(PY) add_student.py $(ARGS)

dry:
	@$(PY) safe_backup.py --dry-run

copy:
	@$(PY) safe_backup.py

hash:
	@$(PY) -c "import hashlib, pathlib; [print(hashlib.sha256(p.read_bytes()).hexdigest(), p) for p in [pathlib.Path('Data/students.xml'), pathlib.Path('Reports/students.xsl'), pathlib.Path('Reports/students.html'), *sorted(pathlib.Path('Backups').glob('*'))]]"

log:
	@tail -n 40 Logs/backup.log

help:
	@echo "make          run all six scripts in order (backup = dry-run)"
	@echo "make check    verify Python 3.10+ and that lxml imports"
	@echo "make setup    create .venv and install from requirements.txt"
	@echo "make info     system_info.py      - environment and path check"
	@echo "make sax      sax_reader.py       - SAX parse, 9 records"
	@echo "make dom      dom_reader.py       - DOM parse, 9 records"
	@echo "make xpath    xpath_report.py     - XPath queries and average grade"
	@echo "make report   transform_report.py - regenerate Reports/students.html"
	@echo "make open     make report, then open Reports/students.html in a browser"
	@echo "make add      add_student.py    - append students (y/n repeats; ARGS=\"...\")"
	@echo "make dry      safe_backup.py --dry-run - preview, copies nothing"
	@echo "make copy     safe_backup.py      - real backup into Backups/"
	@echo "make hash     SHA-256 of sources and of anything in Backups/"
	@echo "make log      tail -n 40 Logs/backup.log"
	@echo "make help     this list"
	@echo
	@echo "Interpreter: $(PY)"
