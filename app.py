import os
import re
from flask import Flask, render_template, request, jsonify, url_for, redirect
from utils.db import init_db, get_company_settings, get_next_invoice_number, save_invoice, get_invoice, list_invoices, delete_invoice, update_company_settings
from utils.excel_sync import sync_invoice_to_excel, delete_invoice_from_excel
from utils.helpers import amount_to_words

app = Flask(__name__, instance_relative_config=True)
app.config.from_mapping(
    SECRET_KEY='dev',
)

if not os.path.exists(app.instance_path):
    os.makedirs(app.instance_path, exist_ok=True)

init_db()

@app.route('/')
def index():
    settings = get_company_settings()
    next_invoice_no = get_next_invoice_number()
    return render_template('index.html', company=settings, next_invoice_no=next_invoice_no)

@app.route('/next-invoice')
def next_invoice():
    next_invoice_no = get_next_invoice_number()
    return jsonify(next_invoice_no=next_invoice_no)

@app.route('/save', methods=['POST'])
def save():
    payload = request.get_json(force=True)
    invoice_no = payload.get('invoice_no', '').strip()
    items = payload.get('items', [])

    if not invoice_no:
        return jsonify(success=False, message='Invoice number is required'), 400
    if not invoice_no.isdigit():
        return jsonify(success=False, message='Invoice number must be an integer'), 400
    invoice_no = str(int(invoice_no))
    if not isinstance(items, list) or len(items) == 0:
        return jsonify(success=False, message='At least one invoice item is required'), 400

    invoice_date = payload.get('invoice_date', '').strip()
    party_name = payload.get('party_name', '').strip()
    party_address = payload.get('party_address', '').strip()
    party_gstin = payload.get('party_gstin', '').strip()
    state = payload.get('state', '').strip()
    state_code = payload.get('state_code', '').strip()
    sgst = float(payload.get('sgst', 0) or 0)
    cgst = float(payload.get('cgst', 0) or 0)

    company_name = payload.get('company_name', '').strip()
    company_address = payload.get('company_address', '').strip()
    company_gstin = payload.get('company_gstin', '').strip()
    company_mobile = payload.get('company_mobile', '').strip()
    company_state = payload.get('company_state', '').strip()
    company_state_code = payload.get('company_state_code', '').strip()
    bank_name = payload.get('bank_name', '').strip()
    bank_branch = payload.get('bank_branch', '').strip()
    account_number = payload.get('account_number', '').strip()
    ifsc_code = payload.get('ifsc_code', '').strip()

    normalized_items = []
    subtotal = 0.0
    for index, item in enumerate(items, start=1):
        item_name = (item.get('item_name') or '').strip()
        item_sub = (item.get('item_sub') or '').strip()
        po_no = (item.get('po_no') or '').strip()
        hsn = (item.get('hsn') or '').strip()
        qty = float(item.get('qty') or 0)
        rate = float(item.get('rate') or 0)
        amount = round(qty * rate, 2)
        subtotal += amount
        normalized_items.append({
            'line_no': index,
            'item_name': item_name,
            'item_sub': item_sub,
            'po_no': po_no,
            'hsn': hsn,
            'qty': qty,
            'rate': rate,
            'amount': amount,
        })

    subtotal = round(subtotal, 2)
    sgst_amount = round(subtotal * sgst / 100.0, 2)
    cgst_amount = round(subtotal * cgst / 100.0, 2)
    total = round(subtotal + sgst_amount + cgst_amount, 2)
    amount_words_value = amount_to_words(total)

    invoice_data = {
        'invoice_no': invoice_no,
        'invoice_date': invoice_date,
        'company_name': company_name,
        'company_address': company_address,
        'company_gstin': company_gstin,
        'company_mobile': company_mobile,
        'company_state': company_state,
        'company_state_code': company_state_code,
        'bank_name': bank_name,
        'bank_branch': bank_branch,
        'account_number': account_number,
        'ifsc_code': ifsc_code,
        'party_name': party_name,
        'party_address': party_address,
        'party_gstin': party_gstin,
        'state': state,
        'state_code': state_code,
        'sgst': sgst,
        'cgst': cgst,
        'subtotal': subtotal,
        'sgst_amount': sgst_amount,
        'cgst_amount': cgst_amount,
        'total': total,
        'amount_words': amount_words_value,
    }

    invoice_id = save_invoice(invoice_data, normalized_items)
    sync_invoice_to_excel(invoice_data, normalized_items)

    return jsonify(success=True, invoice_no=invoice_no, invoice_id=invoice_id)

@app.route('/history')
def history():
    invoices = list_invoices()
    return render_template('history.html', invoices=invoices)

@app.route('/invoice/<invoice_no>')
def invoice_details(invoice_no):
    invoice = get_invoice(invoice_no)
    if not invoice:
        return jsonify(success=False, message='Invoice not found'), 404
    return jsonify(success=True, invoice=invoice)

@app.route('/delete/<invoice_no>', methods=['POST'])
def delete(invoice_no):
    deleted = delete_invoice(invoice_no)
    if not deleted:
        return jsonify(success=False, message='Invoice not found'), 404
    delete_invoice_from_excel(invoice_no)
    return jsonify(success=True)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'GET':
        settings_data = get_company_settings()
        return render_template('settings.html', settings=settings_data)

    payload = request.get_json(force=True)
    update_company_settings(payload)
    return jsonify(success=True)




if __name__ == '__main__':
    app.run(debug=True)
