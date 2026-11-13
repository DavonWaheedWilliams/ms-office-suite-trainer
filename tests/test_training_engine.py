import io
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from training_engine import SCENARIOS, TOPICS, WEEK_PLAN, grade_scenarios, grade_office_file
from safe_uploads import store_upload


def test_fourteen_weeks_and_unique_questions():
    assert len(WEEK_PLAN) == 14
    assert len(SCENARIOS) == len(set(SCENARIOS))
    assert {'Word', 'Excel', 'PowerPoint', 'Access', 'Windows', 'Internet'}.issubset(set(TOPICS))


def test_scenarios_require_every_answer():
    with pytest.raises(ValueError):
        grade_scenarios('Word', {})


def test_scenarios_score_and_feedback():
    items = [q for q in SCENARIOS.values() if q['module'] == 'Excel']
    answers = {q['id']: q['answer_index'] for q in items}
    out = grade_scenarios('Excel', answers)
    assert out['score'] == 100 and out['correct'] == out['total']
    assert all(item['explanation'] for item in out['review'])


def test_word_file_structure():
    from docx import Document
    doc = Document()
    doc.add_heading('Staff policy', 1)
    for _ in range(3):
        doc.add_paragraph('This is a substantive paragraph about an important workplace policy and its procedures.')
    doc.add_table(rows=2, cols=2)
    doc.sections[0].header.paragraphs[0].text = 'Department'
    file = io.BytesIO()
    doc.save(file)
    out = grade_office_file('Word', 'policy.docx', file.getvalue())
    assert out['score'] == 100


def test_excel_file_structure():
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, Reference
    wb = Workbook()
    ws = wb.active
    ws.title = 'Expenses'
    ws.append(['Item', 'Budget', 'Actual', 'Variance'])
    for i in range(2, 7):
        ws.append([f'Item {i}', 50, 40, f'=B{i}-C{i}'])
    chart = BarChart()
    chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=6), titles_from_data=True)
    ws.add_chart(chart, 'F2')
    file = io.BytesIO()
    wb.save(file)
    out = grade_office_file('Excel', 'expenses.xlsx', file.getvalue())
    assert out['score'] == 100


def test_powerpoint_file_structure():
    from pptx import Presentation
    prs = Presentation()
    for i in range(5):
        sl = prs.slides.add_slide(prs.slide_layouts[1])
        sl.shapes.title.text = 'Sources' if i == 4 else f'Slide {i + 1}'
        sl.placeholders[1].text = 'Useful workplace detail'
    prs.slides[1].shapes.add_table(2, 2, 100000, 100000, 4000000, 1200000)
    f = io.BytesIO()
    prs.save(f)
    assert grade_office_file('PowerPoint', 'brief.pptx', f.getvalue())['score'] == 100


def test_mismatched_and_corrupt_files_rejected():
    with pytest.raises(ValueError):
        grade_office_file('Word', 'evil.exe', b'PK!')
    with pytest.raises(ValueError):
        grade_office_file('Excel', 'bad.xlsx', b'not a zip')


class FakeUpload:
    name = '../../unexpected.exe'
    def getvalue(self):
        return b'not allowed'


def test_upload_rejects_unapproved_extensions(tmp_path):
    with pytest.raises(ValueError):
        store_upload(FakeUpload(), tmp_path, 'assignment')
