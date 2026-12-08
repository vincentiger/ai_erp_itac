from __future__ import annotations

from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


def build_quote_docx(values: dict, output_path: str | Path) -> Path:
    """Create a stable quotation document from the saved quote snapshot."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("報價單")
    run.bold = True
    run.font.size = Pt(18)

    p = doc.add_paragraph()
    p.add_run("客戶：").bold = True
    p.add_run(str(values.get("customer_name") or ""))
    p.add_run("\n委託編號：").bold = True
    p.add_run(str(values.get("lab_no") or ""))
    p.add_run("\n報價日期：").bold = True
    p.add_run(datetime.now().strftime("%Y-%m-%d"))

    items = values.get("quote_items") if isinstance(values.get("quote_items"), list) else []
    currency = str(values.get("quote_currency") or "TWD").strip() or "TWD"
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for cell, text in zip(table.rows[0].cells, ("檢查項目", "計價方式", "單價", "小計")):
        cell.text = text
    computed_total = 0.0
    for item in items:
        try:
            price = float(item.get("unit_price"))
        except (TypeError, ValueError):
            price = 0.0
        computed_total += price
        row = table.add_row().cells
        row[0].text = str(item.get("item_name") or "")
        row[1].text = "固定一口價"
        row[2].text = f"{currency} {price:,.2f}"
        row[3].text = f"{currency} {price:,.2f}"

    raw_total = values.get("quote_amount")
    try:
        total = float(raw_total) if raw_total not in (None, "") else computed_total
    except (TypeError, ValueError):
        total = computed_total
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.add_run(f"合計：{currency} {total:,.2f}").bold = True
    doc.add_paragraph("備註：本報價以每個檢查項目固定一口價計算，不因樣品數量增加而倍增。")
    doc.save(output)
    return output
