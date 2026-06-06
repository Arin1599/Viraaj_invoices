import os
import re
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'instance', 'invoices.db')
DEFAULT_SETTINGS = {
    'id': 1,
    'company_name': 'Viraaj Construction',
    'company_address': 'Khasra 133, Bharwaliya Buzurg, Gorakhpur (U.P.) - 273016',
    'company_mobile': '9795594444',
    'company_gstin': '09BKHPR6130C1Z8',
    'state': 'Uttar Pradesh',
    'state_code': '09',
    'bank_name': 'Kotak Mahindra Bank',
    'bank_branch': 'Siddharthpuram Vistar, Taramandal, Gorakhpur',
    'account_number': '5949289653',
    'ifsc_code': 'KKBK0005359',
    'logo_filename': 'logo.png',
}

CREATE_SETTINGS_SQL = '''
CREATE TABLE IF NOT EXISTS company_settings (
    id INTEGER PRIMARY KEY CHECK(id = 1),
    company_name TEXT,
    company_address TEXT,
    company_mobile TEXT,
    company_gstin TEXT,
    state TEXT,
    state_code TEXT,
    bank_name TEXT,
    bank_branch TEXT,
    account_number TEXT,
    ifsc_code TEXT,
    logo_filename TEXT DEFAULT 'logo.png',
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
'''

CREATE_INVOICES_SQL = '''
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT UNIQUE NOT NULL,
    invoice_date TEXT,
    company_name TEXT,
    company_address TEXT,
    company_gstin TEXT,
    company_mobile TEXT,
    company_state TEXT,
    company_state_code TEXT,
    bank_name TEXT,
    bank_branch TEXT,
    account_number TEXT,
    ifsc_code TEXT,
    party_name TEXT,
    party_address TEXT,
    party_gstin TEXT,
    state TEXT,
    state_code TEXT,
    sgst REAL DEFAULT 0,
    cgst REAL DEFAULT 0,
    subtotal REAL DEFAULT 0,
    sgst_amount REAL DEFAULT 0,
    cgst_amount REAL DEFAULT 0,
    total REAL DEFAULT 0,
    amount_words TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
'''

CREATE_ITEMS_SQL = '''
CREATE TABLE IF NOT EXISTS invoice_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL,
    line_no INTEGER NOT NULL,
    item_name TEXT,
    item_sub TEXT,
    po_no TEXT,
    hsn TEXT,
    qty REAL DEFAULT 0,
    rate REAL DEFAULT 0,
    amount REAL DEFAULT 0,
    FOREIGN KEY(invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
);
'''


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(CREATE_SETTINGS_SQL)
    cursor.execute(CREATE_INVOICES_SQL)
    cursor.execute(CREATE_ITEMS_SQL)
    cursor.execute('''INSERT OR IGNORE INTO company_settings (id, company_name, company_address, company_mobile, company_gstin, state, state_code, bank_name, bank_branch, account_number, ifsc_code, logo_filename)
                      VALUES (:id, :company_name, :company_address, :company_mobile, :company_gstin, :state, :state_code, :bank_name, :bank_branch, :account_number, :ifsc_code, :logo_filename);''', DEFAULT_SETTINGS)
    conn.commit()
    conn.close()


def get_company_settings():
    conn = get_connection()
    row = conn.execute('SELECT * FROM company_settings WHERE id = 1').fetchone()
    conn.close()
    if row:
        return dict(row)
    return DEFAULT_SETTINGS.copy()


def update_company_settings(data):
    conn = get_connection()
    conn.execute('''UPDATE company_settings SET
        company_name = :company_name,
        company_address = :company_address,
        company_mobile = :company_mobile,
        company_gstin = :company_gstin,
        state = :state,
        state_code = :state_code,
        bank_name = :bank_name,
        bank_branch = :bank_branch,
        account_number = :account_number,
        ifsc_code = :ifsc_code,
        logo_filename = :logo_filename,
        updated_at = CURRENT_TIMESTAMP
        WHERE id = 1;
    ''', {
        'company_name': data.get('company_name', DEFAULT_SETTINGS['company_name']),
        'company_address': data.get('company_address', DEFAULT_SETTINGS['company_address']),
        'company_mobile': data.get('company_mobile', DEFAULT_SETTINGS['company_mobile']),
        'company_gstin': data.get('company_gstin', DEFAULT_SETTINGS['company_gstin']),
        'state': data.get('state', DEFAULT_SETTINGS['state']),
        'state_code': data.get('state_code', DEFAULT_SETTINGS['state_code']),
        'bank_name': data.get('bank_name', DEFAULT_SETTINGS['bank_name']),
        'bank_branch': data.get('bank_branch', DEFAULT_SETTINGS['bank_branch']),
        'account_number': data.get('account_number', DEFAULT_SETTINGS['account_number']),
        'ifsc_code': data.get('ifsc_code', DEFAULT_SETTINGS['ifsc_code']),
        'logo_filename': data.get('logo_filename', DEFAULT_SETTINGS['logo_filename']),
    })
    conn.commit()
    conn.close()


def get_next_invoice_number():
    conn = get_connection()
    rows = conn.execute('SELECT invoice_no FROM invoices').fetchall()
    conn.close()
    highest = 0
    for row in rows:
        text = row['invoice_no'] or ''
        match = re.search(r'(\d+)$', text)
        if match:
            number = int(match.group(1))
            highest = max(highest, number)
    next_number = highest + 1
    return str(next_number)


def save_invoice(invoice_data, items):
    conn = get_connection()
    cursor = conn.cursor()
    existing = cursor.execute('SELECT id FROM invoices WHERE invoice_no = ?', (invoice_data['invoice_no'],)).fetchone()
    if existing:
        invoice_id = existing['id']
        cursor.execute('''UPDATE invoices SET
            invoice_date = :invoice_date,
            company_name = :company_name,
            company_address = :company_address,
            company_gstin = :company_gstin,
            company_mobile = :company_mobile,
            company_state = :company_state,
            company_state_code = :company_state_code,
            bank_name = :bank_name,
            bank_branch = :bank_branch,
            account_number = :account_number,
            ifsc_code = :ifsc_code,
            party_name = :party_name,
            party_address = :party_address,
            party_gstin = :party_gstin,
            state = :state,
            state_code = :state_code,
            sgst = :sgst,
            cgst = :cgst,
            subtotal = :subtotal,
            sgst_amount = :sgst_amount,
            cgst_amount = :cgst_amount,
            total = :total,
            amount_words = :amount_words,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = :invoice_id;
        ''', {**invoice_data, 'invoice_id': invoice_id})
    else:
        cursor.execute('''INSERT INTO invoices (
            invoice_no, invoice_date, company_name, company_address, company_gstin,
            company_mobile, company_state, company_state_code, bank_name, bank_branch,
            account_number, ifsc_code, party_name, party_address, party_gstin,
            state, state_code, sgst, cgst, subtotal, sgst_amount, cgst_amount, total, amount_words
        ) VALUES (
            :invoice_no, :invoice_date, :company_name, :company_address, :company_gstin,
            :company_mobile, :company_state, :company_state_code, :bank_name, :bank_branch,
            :account_number, :ifsc_code, :party_name, :party_address, :party_gstin,
            :state, :state_code, :sgst, :cgst, :subtotal, :sgst_amount, :cgst_amount, :total, :amount_words
        );''', invoice_data)
        invoice_id = cursor.lastrowid

    cursor.execute('DELETE FROM invoice_items WHERE invoice_id = ?', (invoice_id,))
    for item in items:
        cursor.execute('''INSERT INTO invoice_items (
            invoice_id, line_no, item_name, item_sub, po_no, hsn, qty, rate, amount
        ) VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?
        );''', (
            invoice_id,
            item['line_no'],
            item['item_name'],
            item['item_sub'],
            item['po_no'],
            item['hsn'],
            item['qty'],
            item['rate'],
            item['amount'],
        ))
    conn.commit()
    conn.close()
    return invoice_id


def get_invoice(invoice_no):
    conn = get_connection()
    invoice_row = conn.execute('SELECT * FROM invoices WHERE invoice_no = ?', (invoice_no,)).fetchone()
    if not invoice_row:
        conn.close()
        return None
    invoice = dict(invoice_row)
    items = conn.execute('SELECT line_no, item_name, item_sub, po_no, hsn, qty, rate, amount FROM invoice_items WHERE invoice_id = ? ORDER BY line_no', (invoice_row['id'],)).fetchall()
    conn.close()
    invoice['items'] = [dict(item) for item in items]
    return invoice


def list_invoices():
    conn = get_connection()
    rows = conn.execute('SELECT invoice_no, invoice_date, party_name, total, updated_at FROM invoices ORDER BY updated_at DESC').fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_invoice(invoice_no):
    conn = get_connection()
    cursor = conn.cursor()
    invoice = cursor.execute('SELECT id FROM invoices WHERE invoice_no = ?', (invoice_no,)).fetchone()
    if not invoice:
        conn.close()
        return False
    cursor.execute('DELETE FROM invoices WHERE id = ?', (invoice['id'],))
    conn.commit()
    conn.close()
    return True
