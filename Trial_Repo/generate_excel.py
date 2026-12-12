"""Generate a simple Excel file with sample data.

Requires: pip install openpyxl
Run:      python generate_excel.py
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def create_excel(filename="sample.xlsx"):
    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"

    # Header row
    headers = ["ID", "Name", "Department", "Salary"]
    ws.append(headers)

    # Sample data rows
    data = [
        [1, "Alice", "Engineering", 85000],
        [2, "Bob", "Marketing", 62000],
        [3, "Charlie", "Sales", 58000],
        [4, "Diana", "Engineering", 92000],
        [5, "Ethan", "HR", 55000],
    ]
    for row in data:
        ws.append(row)

    # Total row using an Excel formula
    last_row = ws.max_row
    ws.append(["", "", "Total", f"=SUM(D2:D{last_row})"])

    # Style the header
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", start_color="4472C4")
        cell.alignment = Alignment(horizontal="center")

    # Bold the total row and format salary column as currency
    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
        row[0].number_format = "$#,##0"

    # Column widths
    for col, width in zip("ABCD", [6, 15, 15, 12]):
        ws.column_dimensions[col].width = width

    wb.save(filename)
    print(f"Excel file '{filename}' created successfully.")


if __name__ == "__main__":
    create_excel()
