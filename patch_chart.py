import zipfile,io,openpyxl
from openpyxl.styles import Font
from pathlib import Path
src=Path('presentation.pptx'); dst=Path('presentation_candidate.pptx')
with zipfile.ZipFile(src) as source,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as target:
    for item in source.infolist():
        data=source.read(item.filename)
        if item.filename.endswith('embeddings/package.xlsx'):
            book=openpyxl.load_workbook(io.BytesIO(data));sh=book.active
            sh.cell(sh.max_row+2,1,'Source: UCI WDBC dataset, diagnosis frequency across 569 rows (dataset/wdbc.csv).')
            for row in sh.iter_rows():
                for cell in row:cell.font=Font(name='Inter',size=11)
            sh.column_dimensions['A'].width=23;sh.column_dimensions['B'].width=18
            b=io.BytesIO();book.save(b);data=b.getvalue()
        target.writestr(item,data)

