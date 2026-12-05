<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:ns="http://example.edu/ipt1"
    exclude-result-prefixes="ns">

    <xsl:output method="html" encoding="UTF-8" indent="yes"/>

    <xsl:template match="/ns:students">
        <xsl:text disable-output-escaping="yes">&lt;!DOCTYPE html&gt;&#10;</xsl:text>
        <html lang="en">
            <head>
                <meta charset="UTF-8"/>
                <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
                <title>Student Academic Report</title>
                <style>
                    :root {
                        --bg: #f4f7fb;
                        --card: #ffffff;
                        --primary: #1e3a5f;
                        --accent: #2b6cb0;
                        --border: #d9e2ec;
                        --text: #1f2933;
                        --muted: #52606d;
                        --stripe: #f8fafc;
                    }
                    * {
                        box-sizing: border-box;
                    }
                    body {
                        margin: 0;
                        padding: 2rem 1rem;
                        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                        background-color: var(--bg);
                        color: var(--text);
                        line-height: 1.5;
                    }
                    .container {
                        max-width: 940px;
                        margin: 0 auto;
                        background: var(--card);
                        border: 1px solid var(--border);
                        border-radius: 10px;
                        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
                        overflow: hidden;
                    }
                    header {
                        background: linear-gradient(135deg, var(--primary), var(--accent));
                        color: #ffffff;
                        padding: 1.5rem 2rem;
                    }
                    header h1 {
                        margin: 0 0 0.25rem 0;
                        font-size: 1.5rem;
                        letter-spacing: 0.01em;
                    }
                    header p {
                        margin: 0;
                        font-size: 0.9rem;
                        opacity: 0.9;
                    }
                    main {
                        padding: 1.5rem 2rem;
                    }
                    .toolbar {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 0.75rem;
                        align-items: center;
                        justify-content: space-between;
                        margin-bottom: 1rem;
                    }
                    .search-group {
                        display: flex;
                        flex: 1 1 280px;
                        gap: 0.5rem;
                        align-items: center;
                    }
                    .search-input {
                        flex: 1;
                        min-width: 180px;
                        padding: 0.55rem 0.85rem;
                        border: 1px solid var(--border);
                        border-radius: 6px;
                        font-size: 0.95rem;
                        color: var(--text);
                        background-color: #ffffff;
                    }
                    .search-input:focus {
                        outline: 2px solid rgba(43, 108, 176, 0.25);
                        border-color: var(--accent);
                    }
                    .controls-group {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 0.65rem;
                        align-items: center;
                    }
                    .controls-group label {
                        font-size: 0.88rem;
                        color: var(--muted);
                        display: flex;
                        align-items: center;
                        gap: 0.4rem;
                    }
                    .page-select {
                        padding: 0.45rem 0.6rem;
                        border: 1px solid var(--border);
                        border-radius: 6px;
                        font-size: 0.9rem;
                        background-color: #ffffff;
                        color: var(--text);
                    }
                    .btn {
                        padding: 0.48rem 0.85rem;
                        border: 1px solid var(--border);
                        border-radius: 6px;
                        background-color: #ffffff;
                        color: var(--primary);
                        font-size: 0.88rem;
                        font-weight: 500;
                        cursor: pointer;
                        transition: background-color 0.15s ease, border-color 0.15s ease;
                    }
                    .btn:hover:not(:disabled) {
                        background-color: #eef4fa;
                        border-color: var(--accent);
                    }
                    .btn:disabled {
                        opacity: 0.45;
                        cursor: not-allowed;
                    }
                    .btn.active {
                        background-color: var(--primary);
                        border-color: var(--primary);
                        color: #ffffff;
                    }
                    .status-text {
                        font-size: 0.88rem;
                        color: var(--muted);
                        margin-bottom: 0.75rem;
                    }
                    .table-wrap {
                        overflow-x: auto;
                    }
                    table {
                        width: 100%;
                        border-collapse: collapse;
                        font-size: 0.95rem;
                    }
                    thead th {
                        background-color: #eef4fa;
                        color: var(--primary);
                        text-align: left;
                        padding: 0.75rem 1rem;
                        border-bottom: 2px solid var(--border);
                        font-weight: 600;
                    }
                    tbody td {
                        padding: 0.75rem 1rem;
                        border-bottom: 1px solid var(--border);
                    }
                    tbody tr.alt-row {
                        background-color: var(--stripe);
                    }
                    tbody tr:hover {
                        background-color: #edf2f7;
                    }
                    .mono {
                        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
                    }
                    .badge {
                        display: inline-block;
                        padding: 0.15rem 0.55rem;
                        border-radius: 999px;
                        font-size: 0.8rem;
                        font-weight: 600;
                        background-color: #e6f0fa;
                        color: var(--primary);
                    }
                    .empty-state {
                        padding: 1.5rem 1rem;
                        text-align: center;
                        color: var(--muted);
                        border: 1px dashed var(--border);
                        border-radius: 8px;
                        margin-top: 0.75rem;
                    }
                    .pagination {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 0.75rem;
                        align-items: center;
                        justify-content: space-between;
                        margin-top: 1rem;
                    }
                    .page-info {
                        font-size: 0.88rem;
                        color: var(--muted);
                    }
                    .page-buttons {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 0.35rem;
                        align-items: center;
                    }
                    .ellipsis {
                        padding: 0 0.35rem;
                        color: var(--muted);
                        font-size: 0.9rem;
                    }
                    footer {
                        padding: 1rem 2rem;
                        background-color: #f8fafc;
                        border-top: 1px solid var(--border);
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        font-size: 0.9rem;
                        color: var(--muted);
                    }
                    .summary-count {
                        font-weight: 600;
                        color: var(--primary);
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <header>
                        <h1>Student Academic Report</h1>
                        <p>Generated via XSLT 1.0 from Data/students.xml</p>
                    </header>
                    <main>
                        <div class="toolbar">
                            <div class="search-group">
                                <input id="searchInput" class="search-input" type="search" placeholder="Search by ID, name, program, or grade..." aria-label="Search student records"/>
                                <button id="clearSearch" class="btn" type="button">Clear</button>
                            </div>
                            <div class="controls-group">
                                <label for="pageSizeSelect">
                                    Rows per page
                                    <select id="pageSizeSelect" class="page-select">
                                        <option value="10" selected="selected">10</option>
                                        <option value="25">25</option>
                                        <option value="50">50</option>
                                        <option value="100">100</option>
                                        <option value="0">All</option>
                                    </select>
                                </label>
                            </div>
                        </div>
                        <div id="tableStatus" class="status-text"></div>
                        <div class="table-wrap">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Student ID</th>
                                        <th>Student Name</th>
                                        <th>Program</th>
                                        <th>Grade</th>
                                    </tr>
                                </thead>
                                <tbody id="studentTableBody">
                                    <xsl:for-each select="ns:student">
                                        <tr>
                                            <td class="mono"><xsl:value-of select="@id"/></td>
                                            <td><xsl:value-of select="ns:name"/></td>
                                            <td><span class="badge"><xsl:value-of select="@program"/></span></td>
                                            <td class="mono"><xsl:value-of select="ns:grade"/></td>
                                        </tr>
                                    </xsl:for-each>
                                </tbody>
                            </table>
                        </div>
                        <div id="emptyState" class="empty-state" style="display: none;">
                            No matching student records found.
                        </div>
                        <div id="paginationBar" class="pagination">
                            <span id="pageInfo" class="page-info"></span>
                            <div id="pageButtons" class="page-buttons"></div>
                        </div>
                    </main>
                    <footer>
                        <span>Namespace: http://example.edu/ipt1</span>
                        <span class="summary-count">
                            Total Student Records: <xsl:value-of select="count(ns:student)"/>
                        </span>
                    </footer>
                </div>
                <script><![CDATA[
(function () {
    const tbody = document.getElementById("studentTableBody");
    const allRows = Array.from(tbody.querySelectorAll("tr"));
    const searchInput = document.getElementById("searchInput");
    const clearButton = document.getElementById("clearSearch");
    const pageSizeSelect = document.getElementById("pageSizeSelect");
    const tableStatus = document.getElementById("tableStatus");
    const emptyState = document.getElementById("emptyState");
    const pageInfo = document.getElementById("pageInfo");
    const pageButtons = document.getElementById("pageButtons");

    let currentPage = 1;

    function getFilteredRows() {
        const query = searchInput.value.trim().toLowerCase();
        if (!query) {
            return allRows;
        }
        return allRows.filter(function (row) {
            return row.textContent.toLowerCase().indexOf(query) !== -1;
        });
    }

    function createButton(label, targetPage, disabled, isActive) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn" + (isActive ? " active" : "");
        btn.textContent = label;
        btn.disabled = disabled;
        if (!disabled && !isActive) {
            btn.addEventListener("click", function () {
                currentPage = targetPage;
                render();
            });
        }
        return btn;
    }

    function buildPageList(totalPages, activePage) {
        if (totalPages <= 7) {
            const simple = [];
            for (let p = 1; p <= totalPages; p += 1) {
                simple.push(p);
            }
            return simple;
        }
        const pages = [1];
        const start = Math.max(2, activePage - 1);
        const end = Math.min(totalPages - 1, activePage + 1);
        if (start > 2) {
            pages.push("...");
        }
        for (let p = start; p <= end; p += 1) {
            pages.push(p);
        }
        if (end < totalPages - 1) {
            pages.push("...");
        }
        pages.push(totalPages);
        return pages;
    }

    function render() {
        const filteredRows = getFilteredRows();
        const totalFiltered = filteredRows.length;
        const selectedSize = parseInt(pageSizeSelect.value, 10);
        const pageSize = selectedSize === 0 ? Math.max(totalFiltered, 1) : selectedSize;
        const totalPages = Math.max(1, Math.ceil(totalFiltered / pageSize));

        if (currentPage > totalPages) {
            currentPage = totalPages;
        }
        if (currentPage < 1) {
            currentPage = 1;
        }

        const startIndex = totalFiltered === 0 ? 0 : (currentPage - 1) * pageSize;
        const endIndex = Math.min(startIndex + pageSize, totalFiltered);
        const visibleSet = new Set(filteredRows.slice(startIndex, endIndex));

        let visibleRank = 0;
        allRows.forEach(function (row) {
            if (visibleSet.has(row)) {
                row.style.display = "";
                if (visibleRank % 2 === 1) {
                    row.classList.add("alt-row");
                } else {
                    row.classList.remove("alt-row");
                }
                visibleRank += 1;
            } else {
                row.style.display = "none";
                row.classList.remove("alt-row");
            }
        });

        clearButton.disabled = searchInput.value.length === 0;
        emptyState.style.display = totalFiltered === 0 ? "block" : "none";

        if (totalFiltered === 0) {
            tableStatus.textContent = "Showing 0 of " + allRows.length + " student records";
            pageInfo.textContent = "Page 0 of 0";
            pageButtons.innerHTML = "";
            return;
        }

        const filterNote = totalFiltered < allRows.length
            ? " (filtered from " + allRows.length + " total)"
            : "";
        tableStatus.textContent =
            "Showing " + (startIndex + 1) + "-" + endIndex + " of " + totalFiltered + " records" + filterNote;
        pageInfo.textContent = "Page " + currentPage + " of " + totalPages;

        pageButtons.innerHTML = "";
        pageButtons.appendChild(createButton("Prev", currentPage - 1, currentPage === 1, false));

        const items = buildPageList(totalPages, currentPage);
        items.forEach(function (item) {
            if (item === "...") {
                const span = document.createElement("span");
                span.className = "ellipsis";
                span.textContent = "...";
                pageButtons.appendChild(span);
            } else {
                pageButtons.appendChild(createButton(String(item), item, false, item === currentPage));
            }
        });

        pageButtons.appendChild(createButton("Next", currentPage + 1, currentPage === totalPages, false));
    }

    searchInput.addEventListener("input", function () {
        currentPage = 1;
        render();
    });

    clearButton.addEventListener("click", function () {
        searchInput.value = "";
        currentPage = 1;
        render();
        searchInput.focus();
    });

    pageSizeSelect.addEventListener("change", function () {
        currentPage = 1;
        render();
    });

    render();
})();
                ]]></script>
            </body>
        </html>
    </xsl:template>
</xsl:stylesheet>
