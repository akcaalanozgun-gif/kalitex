from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from services.quality_service import get_quality_record

BASE_DIR = Path(__file__).resolve().parent.parent
EXCEL_DIR = BASE_DIR / 'exports' / 'excel'
PDF_DIR = BASE_DIR / 'exports' / 'pdf'


def _safe_name(value):
    return ''.join(c if c.isalnum() or c in ('-', '_') else '_' for c in str(value))[:60]


def export_quality_excel(record_id):
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    record, items = get_quality_record(record_id)
    if not record:
        raise ValueError('Kayıt bulunamadı.')
    wb = Workbook()
    ws = wb.active
    ws.title = 'Kalite Kontrol'
    ws['A1'] = 'KaliteX AI - Kalite Kontrol Raporu'
    ws['A1'].font = Font(size=18, bold=True)
    ws.merge_cells('A1:D1')
    rows = [
        ('Proje', record['project']), ('Ürün', record['product']), ('Seri No', record['serial_number']),
        ('Müşteri', record['customer']), ('Tarih', record['control_date']), ('Kontrol Eden', record['inspector']),
        ('Genel Durum', record['general_status']), ('Not', record['notes'] or '-')
    ]
    r = 3
    for k, v in rows:
        ws.cell(r,1,k); ws.cell(r,2,v); r += 1
    r += 1
    ws.append(['Kontrol Maddesi', 'Durum', 'Açıklama', 'Fotoğraf'])
    header_row = r
    for item in items:
        ws.append([item['item_title'], item['status'], item['description'] or '-', item['photo_path'] or '-'])
    for row in ws.iter_rows(min_row=header_row, max_row=ws.max_row, min_col=1, max_col=4):
        for cell in row:
            cell.alignment = Alignment(vertical='top', wrap_text=True)
            cell.border = Border(bottom=Side(style='thin', color='D7DEE8'))
        if row[0].row == header_row:
            for cell in row:
                cell.fill = PatternFill('solid', fgColor='101827')
                cell.font = Font(color='FFFFFF', bold=True)
    for col, width in zip('ABCD', [28, 14, 55, 36]):
        ws.column_dimensions[col].width = width
    filename = f"kalite_raporu_{record_id}_{_safe_name(record['serial_number'])}.xlsx"
    path = EXCEL_DIR / filename
    wb.save(path)
    return path


def export_quality_pdf(record_id):
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    record, items = get_quality_record(record_id)
    if not record:
        raise ValueError('Kayıt bulunamadı.')
    filename = f"kalite_raporu_{record_id}_{_safe_name(record['serial_number'])}.pdf"
    path = PDF_DIR / filename
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    story = [Paragraph('KaliteX AI - Kalite Kontrol Raporu', styles['Title']), Spacer(1, 12)]
    info = [
        ['Proje', record['project'], 'Ürün', record['product']],
        ['Seri No', record['serial_number'], 'Müşteri', record['customer']],
        ['Tarih', record['control_date'], 'Kontrol Eden', record['inspector']],
        ['Genel Durum', record['general_status'], 'Oluşturma', record['created_at']],
    ]
    t = Table(info, colWidths=[70, 170, 80, 170])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.whitesmoke),('GRID',(0,0),(-1,-1),0.5,colors.lightgrey),('FONTNAME',(0,0),(-1,-1),'Helvetica')]))
    story += [t, Spacer(1, 14)]
    data = [['Kontrol Maddesi', 'Durum', 'Açıklama']]
    for item in items:
        data.append([item['item_title'], item['status'], item['description'] or '-'])
    tbl = Table(data, colWidths=[160, 70, 280])
    tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#101827')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.5,colors.lightgrey),('VALIGN',(0,0),(-1,-1),'TOP')]))
    story.append(tbl)
    doc.build(story)
    return path
