"""Excel files are built from what users typed in: a value that starts with
"=" must stay text, never become a formula (=HYPERLINK(...), =cmd|...)."""

import json
import uuid
from datetime import datetime
from io import BytesIO

import xlsxwriter
from explorer.exporters import ExcelExporter

# xlsxwriter options for every workbook of the application
XLSX_OPTIONS = {"strings_to_formulas": False}


def set_cell(ws, row, column, value):
    """openpyxl: ws.cell() that keeps a string starting with "=" as text."""
    cell = ws.cell(row=row, column=column, value=value)
    if isinstance(value, str) and value.startswith("="):
        cell.data_type = "s"
    return cell


class TextExcelExporter(ExcelExporter):
    """explorer's Excel exporter (EXPLORER_DATA_EXPORTERS), with XLSX_OPTIONS."""

    def _get_output(self, res, **kwargs):
        output = BytesIO()
        wb = xlsxwriter.Workbook(output, {"in_memory": True, **XLSX_OPTIONS})
        ws = wb.add_worksheet(name=self._format_title())

        header_style = wb.add_format({"bold": True})
        for col, header in enumerate(res.header_strings):
            ws.write(0, col, header, header_style)

        for row, data_row in enumerate(res.data, start=1):
            for col, data in enumerate(data_row):
                # xlsxwriter can't handle timezone-aware datetimes or UUIDs
                if isinstance(data, (datetime, uuid.UUID)):
                    data = str(data)
                # JSON and Array fields
                if isinstance(data, (dict, list)):
                    data = json.dumps(data)
                ws.write(row, col, data)

        wb.close()
        return output
