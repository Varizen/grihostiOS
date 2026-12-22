"""Fix the XML defect that makes Excel refuse to open the RFQ workbooks.

Defect: sheets that have a <selection pane="bottomLeft"/> but NO <pane>
element. Excel 16 rejects such a file outright ("Unable to get the Open
property of the Workbooks class"). It comes from the source workbook:
3 of its 8 sheets are affected (RFQ Summary, Material Samples,
Drawing Register).

Fix: clear the orphan selection on sheets that have no frozen pane.
Sheets that do have a pane keep their selection untouched.
"""

import openpyxl

FILES = [
    r"C:\Users\ShoebTahseen\Downloads\RFQ_Site_A_Elevated_Modular_Container_Home.xlsx",
    r"C:\Users\ShoebTahseen\Downloads\RFQ_Site_B_Elevated_Modular_Container_Home.xlsx",
]


def fix(path):
    wb = openpyxl.load_workbook(path)
    touched = []
    for ws in wb.worksheets:
        if ws.freeze_panes:
            continue
        sels = ws.sheet_view.selection
        if sels:
            ws.sheet_view.selection = []
            touched.append(ws.title)
    if touched:
        wb.save(path)
    return touched


if __name__ == "__main__":
    for f in FILES:
        t = fix(f)
        print(f"{f.split(chr(92))[-1]}: cleared selection on {t or 'nothing'}")
