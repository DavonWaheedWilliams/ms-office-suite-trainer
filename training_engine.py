"""Pure learning content and Office artifact checks for the MS Office trainer.

The structural checks are formative feedback, not a substitute for instructor review.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from typing import Any

WEEK_PLAN = [
    (1, "Windows and digital file management", "Create a named folder tree, capture screenshots, and zip a submission"),
    (2, "Internet, search, and digital safety", "Evaluate source credibility and write a source log"),
    (3, "Word: documents and formatting", "Write and format a business memo"),
    (4, "Word: styles, tables, and accessibility", "Build an accessible multipage policy report"),
    (5, "Excel: data entry, formatting, and references", "Build an expense-tracking workbook"),
    (6, "Excel: formulas and functions", "Calculate a budget with SUM, IF, and absolute references"),
    (7, "Excel: charts, tables, and analysis", "Create a chart and evidence-based summary"),
    (8, "Excel: applied workplace project", "Submit an Excel decision dashboard"),
    (9, "Access: relational database foundations", "Plan tables, primary keys, and relationships"),
    (10, "Access: queries, forms, and reports", "Build a small database and document query results"),
    (11, "PowerPoint: visual storytelling", "Design slides for a business briefing"),
    (12, "Outlook, Teams, and OneDrive collaboration", "Schedule, coordinate, and share a project safely"),
    (13, "Integrated Office capstone", "Combine Word, Excel, Access, and PowerPoint deliverables"),
    (14, "Capstone presentation and skills demonstration", "Present, reflect, and complete the practical assessment"),
]

# Each question evaluates a workplace decision, not a memorized shortcut.
# ID, domain, question, choices, correct choice, explanation.
_SCENARIOS = [
    ("win01", "Windows", "A file was downloaded and needs to be found later. Best first step?", ["Move it to a clearly named project folder", "Leave it in Downloads permanently", "Rename it file1", "Email it to yourself"], 0, "A named folder hierarchy and descriptive filename support later retrieval."),
    ("win02", "Windows", "A teammate requests five related documents as one attachment. What works best?", ["Rename all files PDF", "Create a ZIP archive", "Delete the originals", "Paste screenshots into an email"], 1, "A ZIP archive bundles files without changing their original formats."),
    ("win03", "Windows", "Which filename is easiest to identify and version?", ["finalfinal2.docx", "Document.docx", "Staff_Memo_2026-11_v2.docx", "Untitled.docx"], 2, "Descriptive, dated filenames reduce confusion about versions."),
    ("net01", "Internet", "A page reports a surprising statistic with no source. Best research action?", ["Repeat the number", "Check the primary data or original study", "Trust the first search result", "Accept social-media reposts"], 1, "Verify important claims against primary sources and documented methods."),
    ("net02", "Internet", "A shared computer prompts you to save a password. Best action?", ["Save to browser", "Send password in chat", "Decline and sign out when finished", "Use the same password everywhere"], 2, "Avoid storing credentials on a shared computer and sign out after work."),
    ("net03", "Internet", "A source has no author, publication date, or evidence. How should you use it?", ["As the only citation", "As confirmed fact", "Treat it cautiously and seek stronger sources", "Change its date"], 2, "Author, publication date, and supporting evidence help establish source reliability."),
    ("wd01", "Word", "A 20-page report needs an automatic table of contents. Best method?", ["Manually type page numbers", "Apply built-in heading styles", "Change document theme", "Add a text box"], 1, "Heading styles support automatic tables of contents and document navigation."),
    ("wd02", "Word", "A colleague needs a record of edits. Which feature?", ["WordArt", "Track Changes", "Margins", "Page Color"], 1, "Track Changes records revisions for review."),
    ("wd03", "Word", "An image conveys important information. What improves accessibility?", ["Smaller font", "Decorative border", "Meaningful alternative text", "More animation"], 2, "Alternative text conveys the image's purpose to screen-reader users."),
    ("ex01", "Excel", "Copying a tax-rate formula should keep one tax-rate cell fixed. What syntax?", ["A1", "$A$1", "A:A", "A1:A9"], 1, "Absolute references such as $A$1 remain fixed when formulas are copied."),
    ("ex02", "Excel", "A budget compares planned versus actual expenses. Which formula gives the difference?", ["=SUM(A1:B1)", "=B2-C2", "=COUNT(B2)", "=AVERAGE(A1)"], 1, "Subtract actual from planned when the worksheet labels B as planned and C as actual."),
    ("ex03", "Excel", "Sales by month should be shown as a trend. Which chart is most suitable?", ["Line chart", "Pie chart", "Scatter without time", "3-D donut chart"], 0, "A line chart makes change over time easier to inspect."),
    ("ac01", "Access", "A customer table should uniquely identify each person. Use a...", ["Page break", "Primary key", "Slide title", "Footer"], 1, "A primary key identifies each record uniquely."),
    ("ac02", "Access", "Orders belong to customers. How should tables connect?", ["Same field as a long paragraph", "A foreign key in Orders", "One worksheet per person", "A slide transition"], 1, "An Orders foreign key references the customer primary key."),
    ("ac03", "Access", "You need all orders over $500. Which feature?", ["Filter in a query", "Change theme", "Insert animation", "Merge cells"], 0, "A query expresses record-selection criteria such as an amount threshold."),
    ("pp01", "PowerPoint", "A presentation contains dense paragraphs. What revision helps an audience follow?", ["Smaller text", "One main message per slide", "More transition effects", "Read the paragraph aloud verbatim"], 1, "Prioritize the main message and move detail into speaker notes or a handout."),
    ("pp02", "PowerPoint", "Your chart has three unlabeled series. Best correction?", ["Remove the chart title", "Add clear labels and context", "Add animation", "Rotate the chart"], 1, "Charts need labels, units, and a title explaining the comparison."),
    ("pp03", "PowerPoint", "A student needs to present to an audience with low vision. Best approach?", ["High contrast and readable type", "Light gray 10-point text", "Use color alone for meaning", "Put everything in a screenshot"], 0, "Readable text, contrast, and multiple visual cues improve accessibility."),
    ("ol01", "Outlook", "A meeting has 8 participants and needs a shared time. What should you send?", ["A calendar invitation", "An unscheduled group email", "A screenshot", "A Word comment"], 0, "A calendar invitation includes the time, location or meeting link, and invitees."),
    ("ol02", "Outlook", "An email includes confidential student data. Before sending, what matters most?", ["Subject line punctuation", "Recipient addresses and attachment permissions", "Font color", "Emoji count"], 1, "Verify recipients and whether confidential data should be shared."),
    ("ol03", "Outlook", "You need someone to act by Friday. What improves the email?", ["No subject", "A specific request and deadline", "An unrelated attachment", "A long introductory story"], 1, "Specific action, owner, and due date make follow-up clearer."),
    ("tm01", "Teams", "A group wants decisions visible to every project member. Best place?", ["A project channel", "A private one-to-one message", "An unshared local note", "An unrelated chat"], 0, "Channel discussions maintain shared context and a project history."),
    ("tm02", "Teams", "A meeting ended with three tasks. What should be recorded?", ["Only the next meeting date", "Action, owner, and due date", "Everyone's favorite color", "An empty meeting chat"], 1, "Action items need an owner and a deadline."),
    ("tm03", "Teams", "A participant cannot hear. What helps?", ["Live captions when available", "Disable chat", "Speak faster", "Remove screen sharing"], 0, "Captions support access to spoken information."),
    ("od01", "OneDrive", "A colleague only needs to read a file. Which share setting is safer?", ["Anyone with edit access", "Specific people with view permission", "Post a public edit link", "Share your password"], 1, "Least-privilege sharing grants only the access needed."),
    ("od02", "OneDrive", "Two collaborators changed the same document. What prevents lost work?", ["Delete one copy immediately", "Use version history and coauthoring", "Overwrite without review", "Move to Downloads"], 1, "Version history helps inspect and recover changes."),
    ("od03", "OneDrive", "A project ended and external users no longer need access. Next step?", ["Leave all links active", "Review and remove unneeded permissions", "Email the file to everyone", "Turn off all backups"], 1, "Review shared access as responsibilities change."),
]

SCENARIOS = {x[0]: {"id": x[0], "module": x[1], "question": x[2], "choices": x[3], "answer_index": x[4], "explanation": x[5]} for x in _SCENARIOS}
TOPICS = list(dict.fromkeys(x["module"] for x in SCENARIOS.values()))


def grade_scenarios(module: str, responses: dict[str, int | None]) -> dict[str, Any]:
    selected = [x for x in SCENARIOS.values() if x["module"] == module]
    if not selected:
        raise ValueError("Unknown scenario module")
    if any(responses.get(x["id"]) is None for x in selected):
        raise ValueError("Answer every question before submitting")
    review = [{"id": x["id"], "question": x["question"], "your_answer": x["choices"][responses[x["id"]]],
               "correct_answer": x["choices"][x["answer_index"]], "correct": responses[x["id"]] == x["answer_index"],
               "explanation": x["explanation"]} for x in selected]
    count = sum(x["correct"] for x in review)
    return {"score": round(100 * count / len(selected)), "correct": count, "total": len(selected), "review": review}


def _result(checks: list[tuple[str, bool]]) -> dict[str, Any]:
    return {"score": round(100 * sum(ok for _, ok in checks) / len(checks)),
            "checks": [{"criterion": name, "passed": bool(ok)} for name, ok in checks]}


def grade_office_file(kind: str, filename: str, contents: bytes) -> dict[str, Any]:
    if len(contents) > 12 * 1024 * 1024:
        raise ValueError("Upload is larger than the 12 MB limit")
    extension = {"Word": ".docx", "Excel": ".xlsx", "PowerPoint": ".pptx"}.get(kind)
    if extension is None:
        raise ValueError("Unsupported artifact type")
    if Path(filename).suffix.lower() != extension:
        raise ValueError(f"Upload a {extension} file for this exercise")
    if not contents.startswith(b"PK"):
        raise ValueError("File is not a valid Office Open XML file")
    try:
        # Office Open XML uses ZIP containers. Reject oversized expanded content.
        with ZipFile(BytesIO(contents)) as archive:
            members = archive.infolist()
            if len(members) > 3000 or sum(info.file_size for info in members) > 50 * 1024 * 1024:
                raise ValueError("Office file expands beyond the safety limit")
        if kind == "Word":
            from docx import Document
            doc = Document(BytesIO(contents))
            meaningful = [p.text.strip() for p in doc.paragraphs if len(p.text.strip()) > 15]
            headings = [p for p in doc.paragraphs if p.style and p.style.name.startswith("Heading")]
            checks = [
                ("At least one built-in heading style", bool(headings)),
                ("At least three substantial paragraphs", len(meaningful) >= 3),
                ("A table with at least two rows and two columns", any(len(t.rows) >= 2 and len(t.columns) >= 2 for t in doc.tables)),
                ("A nonempty header or footer", any(any(p.text.strip() for p in s.header.paragraphs + s.footer.paragraphs) for s in doc.sections)),
            ]
        elif kind == "Excel":
            from openpyxl import load_workbook
            wb = load_workbook(BytesIO(contents), read_only=False, data_only=False)
            sh = wb["Expenses"] if "Expenses" in wb.sheetnames else wb.active
            head = [str(sh.cell(1, c).value or "").strip().lower() for c in range(1, 5)]
            nonempty_rows = sum(1 for row in sh.iter_rows(min_row=2, max_col=3, values_only=True) if sum(v is not None for v in row) >= 2)
            formula = any(cell.data_type == "f" for row in sh.iter_rows() for cell in row)
            chart = any(bool(x._charts) for x in wb.worksheets)
            checks = [
                ("Worksheet named Expenses", "Expenses" in wb.sheetnames),
                ("Headers Item, Budget, Actual", head[:3] == ["item", "budget", "actual"]),
                ("At least five data rows", nonempty_rows >= 5),
                ("At least one Excel formula", formula),
                ("At least one chart", chart),
            ]
        else:
            from pptx import Presentation
            deck = Presentation(BytesIO(contents))
            titled = sum(bool(sl.shapes.title and sl.shapes.title.text.strip()) for sl in deck.slides)
            content = sum(bool(any(shape.has_text_frame and shape.text.strip() for shape in sl.shapes)) for sl in deck.slides)
            visuals = any(any(shape.has_chart or shape.has_table for shape in sl.shapes) for sl in deck.slides)
            sources = any("sources" in " ".join(shape.text.lower() for shape in sl.shapes if shape.has_text_frame) or
                          "references" in " ".join(shape.text.lower() for shape in sl.shapes if shape.has_text_frame) for sl in deck.slides)
            checks = [
                ("At least five slides", len(deck.slides) >= 5),
                ("At least four slides have titles", titled >= 4),
                ("At least four slides include text", content >= 4),
                ("At least one native chart or table", visuals),
                ("A Sources or References slide", sources),
            ]
        return _result(checks)
    except (ValueError, OSError, KeyError, ImportError, BadZipFile) as error:
        raise ValueError(f"Unable to inspect this Office file: {error}") from error
    except Exception as error:
        raise ValueError("Unable to open this Office file. Check the file and try again.") from error
