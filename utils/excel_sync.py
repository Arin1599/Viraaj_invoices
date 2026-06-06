import os
from openpyxl import Workbook, load_workbook

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_PATH = os.path.join(BASE_DIR, 'data', 'invoice_history.xlsx')
INVOICE_COLUMNS = [
    'invoice_no', 'invoice_date', 'company_name', 'company_address', 'company_gstin',
    'company_mobile', 'company_state', 'company_state_code', 'bank_name', 'bank_branch',
    'account_number', 'ifsc_code', 'party_name', 'party_address', 'party_gstin',
    'state', 'state_code', 'sgst', 'cgst', 'subtotal', 'sgst_amount', 'cgst_amount',
    'total', 'amount_words'
]
ITEM_COLUMNS = [
    'invoice_no', 'line_no', 'item_name', 'item_sub', 'po_no', 'hsn', 'qty', 'rate', 'amount'
]


def ensure_workbook():
    os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
    if not os.path.exists(EXCEL_PATH):
        wb = Workbook()
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        wb.create_sheet('Invoices')
        wb.create_sheet('InvoiceItems')
        wb.save(EXCEL_PATH)
    wb = load_workbook(EXCEL_PATH)
    if 'Invoices' not in wb.sheetnames:
        wb.create_sheet('Invoices')
    if 'InvoiceItems' not in wb.sheetnames:
        wb.create_sheet('InvoiceItems')
    return wb


def sync_invoice_to_excel(invoice_data, items):
    wb = ensure_workbook()
    invoices = wb['Invoices']
    items_sheet = wb['InvoiceItems']

    if invoices.max_row < 1:
        invoices.append(INVOICE_COLUMNS)
    if items_sheet.max_row < 1:
        items_sheet.append(ITEM_COLUMNS)

    remove_rows_by_invoice(invoices, invoice_data['invoice_no'])
    remove_rows_by_invoice(items_sheet, invoice_data['invoice_no'])

    invoices.append([invoice_data.get(col, '') for col in INVOICE_COLUMNS])
    for item in items:
        items_sheet.append([
            invoice_data['invoice_no'],
            item.get('line_no', ''),
            item.get('item_name', ''),
            item.get('item_sub', ''),
            item.get('po_no', ''),
            item.get('hsn', ''),
            item.get('qty', 0),
            item.get('rate', 0),
            item.get('amount', 0),
        ])
    wb.save(EXCEL_PATH)


def delete_invoice_from_excel(invoice_no):
    if not os.path.exists(EXCEL_PATH):
        return
    wb = load_workbook(EXCEL_PATH)
    if 'Invoices' in wb.sheetnames:
        remove_rows_by_invoice(wb['Invoices'], invoice_no)
    if 'InvoiceItems' in wb.sheetnames:
        remove_rows_by_invoice(wb['InvoiceItems'], invoice_no)
    wb.save(EXCEL_PATH)


def remove_rows_by_invoice(sheet, invoice_no):
    rows_to_delete = []
    for idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        if row and row[0] == invoice_no:
            rows_to_delete.append(idx)
    for row_index in reversed(rows_to_delete):
        sheet.delete_rows(row_index)
