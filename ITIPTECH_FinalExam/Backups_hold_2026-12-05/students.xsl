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
                        max-width: 880px;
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
                    tbody tr:nth-child(even) {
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
                        <table>
                            <thead>
                                <tr>
                                    <th>Student ID</th>
                                    <th>Student Name</th>
                                    <th>Program</th>
                                    <th>Grade</th>
                                </tr>
                            </thead>
                            <tbody>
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
                    </main>
                    <footer>
                        <span>Namespace: http://example.edu/ipt1</span>
                        <span class="summary-count">
                            Total Student Records: <xsl:value-of select="count(ns:student)"/>
                        </span>
                    </footer>
                </div>
            </body>
        </html>
    </xsl:template>
</xsl:stylesheet>
