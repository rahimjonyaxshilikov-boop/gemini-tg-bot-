from pathlib import Path
from docx import Document
from openpyxl import Workbook
from pptx import Presentation


def make_docx(title: str, body: str, out_dir: str) -> Path:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    path = Path(out_dir) / "output.docx"
    doc = Document()
    doc.add_heading(title, level=1)
    for line in body.splitlines():
        if line.strip():
            doc.add_paragraph(line.strip())
    doc.save(path)
    return path


def make_xlsx(headers: list[str], rows: list[list[str]], out_dir: str) -> Path:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    path = Path(out_dir) / "output.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(headers)
    for row in rows:
        ws.append(row)
    wb.save(path)
    return path


def make_pptx(title: str, slides: list[tuple[str, str]], out_dir: str) -> Path:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    path = Path(out_dir) / "output.pptx"
    prs = Presentation()
    s0 = prs.slides.add_slide(prs.slide_layouts[0])
    s0.shapes.title.text = title
    for heading, bullet in slides:
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = heading
        s.placeholders[1].text = bullet
    prs.save(path)
    return path
  
