function formatCurrency(value) {
  const number = Number(value) || 0;
  return number.toFixed(2);
}

function amountToWords(amount) {
  const units = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten',
    'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen',
    'Eighteen', 'Nineteen'];
  const tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety'];

  function convertTwoDigits(n) {
    if (n < 20) return units[n];
    const tenUnit = Math.floor(n / 10);
    const rest = n % 10;
    return tens[tenUnit] + (rest ? ' ' + units[rest] : '');
  }

  function convertThreeDigits(n) {
    const hundred = Math.floor(n / 100);
    const rest = n % 100;
    if (hundred && rest) return `${units[hundred]} Hundred ${convertTwoDigits(rest)}`;
    if (hundred) return `${units[hundred]} Hundred`;
    return convertTwoDigits(rest);
  }

  function formatIndian(n) {
    let words = '';
    const crore = Math.floor(n / 10000000);
    n %= 10000000;
    const lakh = Math.floor(n / 100000);
    n %= 100000;
    const thousand = Math.floor(n / 1000);
    n %= 1000;
    const hundreds = n;

    if (crore) words += `${convertThreeDigits(crore)} Crore `;
    if (lakh) words += `${convertThreeDigits(lakh)} Lakh `;
    if (thousand) words += `${convertThreeDigits(thousand)} Thousand `;
    if (hundreds) words += `${convertThreeDigits(hundreds)} `;
    return words.trim();
  }

  const value = Number(amount) || 0;
  const integerPart = Math.floor(value);
  const decimalPart = Math.round((value - integerPart) * 100);
  let words = integerPart === 0 ? 'Zero Rupees' : `${formatIndian(integerPart)} Rupees`;
  if (decimalPart) {
    words += ` and ${formatIndian(decimalPart)} Paise`;
  }
  return `${words} only`;
}

function getInputValue(selector) {
  const el = document.querySelector(selector);
  return el ? el.value.trim() : '';
}

function setInputValue(selector, value) {
  const el = document.querySelector(selector);
  if (el) el.value = value;
}

function parseFloatOrZero(value) {
  const parsed = parseFloat(value);
  return Number.isFinite(parsed) ? parsed : 0;
}

let invoiceItems = [];

function renderItems() {
  const body = document.getElementById('items-body');
  if (!body) return;
  body.innerHTML = '';

  invoiceItems.forEach((item, index) => {
    const row = document.createElement('tr');
    row.dataset.index = index;

    const serialCell = document.createElement('td');
    serialCell.textContent = index + 1;

    const particularsCell = document.createElement('td');
    particularsCell.innerHTML = `
      <input type="text" class="table-input item-name" placeholder="Item description" value="${item.item_name || ''}">
      <input type="text" class="table-input item-sub" placeholder="Sub item / code" value="${item.item_sub || ''}">
      <input type="text" class="table-input po-no" placeholder="PO No" value="${item.po_no || ''}">
    `;

    const hsnCell = document.createElement('td');
    hsnCell.innerHTML = `<input type="text" class="table-input hsn" value="${item.hsn || ''}">`;

    const qtyCell = document.createElement('td');
    qtyCell.innerHTML = `<input type="number" min="0" step="0.01" class="table-input qty" value="${item.qty || 0}">`;

    const rateCell = document.createElement('td');
    rateCell.innerHTML = `<input type="number" min="0" step="0.01" class="table-input rate" value="${item.rate || 0}">`;

    const amountCell = document.createElement('td');
    amountCell.textContent = formatCurrency(item.amount || 0);
    amountCell.className = 'amount-cell';

    const actionCell = document.createElement('td');
    actionCell.style.textAlign = 'center';
    actionCell.className = 'no-print';
    const removeButton = document.createElement('button');
    removeButton.type = 'button';
    removeButton.className = 'icon-button no-print';
    removeButton.setAttribute('aria-label', 'Remove item');
    removeButton.textContent = '✕';
    removeButton.addEventListener('click', () => removeItem(index));
    actionCell.appendChild(removeButton);

    row.append(serialCell, particularsCell, hsnCell, qtyCell, rateCell, amountCell, actionCell);

    const rowInputs = row.querySelectorAll('input');
    rowInputs.forEach((input) => {
      input.addEventListener('input', () => {
        const classes = Array.from(input.classList);
        let field = null;

        if (classes.includes('qty')) field = 'qty';
        else if (classes.includes('rate')) field = 'rate';
        else if (classes.includes('item-name')) field = 'item_name';
        else if (classes.includes('item-sub')) field = 'item_sub';
        else if (classes.includes('po-no')) field = 'po_no';
        else if (classes.includes('hsn')) field = 'hsn';

        if (!field) return;

        invoiceItems[index][field] = field === 'qty' || field === 'rate'
          ? parseFloatOrZero(input.value)
          : input.value;
        invoiceItems[index].amount = parseFloat((invoiceItems[index].qty || 0) * (invoiceItems[index].rate || 0)).toFixed(2);
        amountCell.textContent = formatCurrency(invoiceItems[index].amount);
        renderInvoiceTotals();
      });
    });

    body.appendChild(row);
  });

  renderInvoiceTotals();
}

function updateRowListeners() {
  // Event handlers are attached directly during renderItems(), so no extra listener pass is needed.
}

function addItem() {
  invoiceItems.push({
    item_name: '',
    item_sub: '',
    po_no: '',
    hsn: '',
    qty: 0,
    rate: 0,
    amount: 0,
  });
  renderItems();
}

function removeItem(index) {
  invoiceItems.splice(index, 1);
  renderItems();
}

function collectInvoiceData() {
  const items = invoiceItems.map((item, idx) => ({
    line_no: idx + 1,
    item_name: item.item_name || '',
    item_sub: item.item_sub || '',
    po_no: item.po_no || '',
    hsn: item.hsn || '',
    qty: parseFloatOrZero(item.qty),
    rate: parseFloatOrZero(item.rate),
    amount: parseFloatOrZero(item.amount),
  })).filter((item) => item.item_name || item.hsn || item.qty || item.rate);

  const sgst = parseFloatOrZero(getInputValue('#f-sgst'));
  const cgst = parseFloatOrZero(getInputValue('#f-cgst'));
  const subtotal = items.reduce((sum, row) => sum + (typeof row.amount === 'number' ? row.amount : parseFloatOrZero(row.amount)), 0);
  const sgstAmount = parseFloat((subtotal * sgst) / 100).toFixed(2);
  const cgstAmount = parseFloat((subtotal * cgst) / 100).toFixed(2);
  const total = parseFloat(subtotal + parseFloat(sgstAmount) + parseFloat(cgstAmount)).toFixed(2);

  return {
    invoice_no: getInputValue('#f-invoice-no'),
    invoice_date: getInputValue('#f-invoice-date'),
    company_name: getInputValue('#f-company-name'),
    company_address: getInputValue('#f-company-address'),
    company_gstin: getInputValue('#f-company-gstin'),
    company_mobile: getInputValue('#f-company-mobile'),
    company_state: getInputValue('#f-company-state'),
    company_state_code: getInputValue('#f-company-state-code'),
    bank_name: getInputValue('#f-bank-name'),
    bank_branch: getInputValue('#f-bank-branch'),
    account_number: getInputValue('#f-account-number'),
    ifsc_code: getInputValue('#f-ifsc-code'),
    party_name: getInputValue('#f-party-name'),
    party_address: getInputValue('#f-party-address'),
    party_gstin: getInputValue('#f-party-gstin'),
    state: getInputValue('#f-state'),
    state_code: getInputValue('#f-state-code'),
    sgst,
    cgst,
    subtotal: parseFloat(subtotal.toFixed(2)),
    sgst_amount: parseFloat(sgstAmount),
    cgst_amount: parseFloat(cgstAmount),
    total: parseFloat(total),
    amount_words: amountToWords(total),
    items,
  };
}

function renderInvoiceTotals() {
  const data = collectInvoiceData();
  const subtotalEl = document.getElementById('d-subtotal');
  const sgstAmountEl = document.getElementById('d-sgst-amount');
  const cgstAmountEl = document.getElementById('d-cgst-amount');
  const totalEl = document.getElementById('d-total');
  const amountWords = document.getElementById('d-amount-words');

  if (subtotalEl) subtotalEl.textContent = formatCurrency(data.subtotal);
  if (sgstAmountEl) sgstAmountEl.textContent = formatCurrency(data.sgst_amount);
  if (cgstAmountEl) cgstAmountEl.textContent = formatCurrency(data.cgst_amount);
  if (totalEl) totalEl.textContent = formatCurrency(data.total);
  if (amountWords) amountWords.textContent = amountToWords(data.total);
}

function validateInvoiceNumber(invoiceNo) {
  return /^\d+$/.test(invoiceNo);
}

async function saveInvoice() {
  const data = collectInvoiceData();
  if (!data.invoice_no) {
    alert('Invoice number is required.');
    return;
  }
  if (!validateInvoiceNumber(data.invoice_no)) {
    alert('Invoice number must be an integer.');
    return;
  }
  if (!data.invoice_date) {
    alert('Invoice date is required.');
    return;
  }
  if (!data.items.length) {
    alert('Please add at least one invoice item.');
    return;
  }

  const response = await fetch('/save', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  const result = await response.json();
  if (result.success) {
    alert('Invoice saved successfully.');
    const nextRequest = await fetch('/next-invoice');
    const nextJson = await nextRequest.json();
    window.DEFAULT_NEXT_INVOICE_NO = nextJson.next_invoice_no;
  } else {
    alert(result.message || 'Unable to save invoice.');
  }
}

async function generatePdf() {
  const invoiceNo = getInputValue('#f-invoice-no');
  if (!invoiceNo) {
    alert('Invoice number is required to generate PDF.');
    return;
  }

  const response = await fetch('/generate-pdf', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ invoice_no: invoiceNo }),
  });
  const result = await response.json();
  if (result.success && result.pdf_url) {
    window.open(result.pdf_url, '_blank');
  } else {
    alert(result.message || 'Failed to generate PDF');
  }
}

function newInvoice() {
  invoiceItems = [];
  addItem();
  setInputValue('#f-invoice-no', window.DEFAULT_NEXT_INVOICE_NO || '');
  setInputValue('#f-invoice-date', new Date().toISOString().slice(0, 10));
  setInputValue('#f-party-name', '');
  setInputValue('#f-party-address', '');
  setInputValue('#f-party-gstin', '');
  setInputValue('#f-state', getInputValue('#f-company-state'));
  setInputValue('#f-state-code', getInputValue('#f-company-state-code'));
  setInputValue('#f-sgst', '2.5');
  setInputValue('#f-cgst', '2.5');
  renderItems();
}

async function openInvoice(invoiceNo) {
  if (!invoiceNo) {
    alert('Invoice number is required.');
    return;
  }
  const response = await fetch(`/invoice/${encodeURIComponent(invoiceNo)}`);
  if (!response.ok) {
    alert('Invoice not found.');
    return;
  }
  const data = await response.json();
  if (data.success) {
    applyOpenedInvoice(data.invoice);
  } else {
    alert(data.message || 'Invoice not found.');
  }
}

function applyOpenedInvoice(invoice) {
  setInputValue('#f-invoice-no', invoice.invoice_no);
  setInputValue('#f-invoice-date', invoice.invoice_date);
  setInputValue('#f-party-name', invoice.party_name);
  setInputValue('#f-party-address', invoice.party_address);
  setInputValue('#f-party-gstin', invoice.party_gstin);
  setInputValue('#f-state', invoice.state);
  setInputValue('#f-state-code', invoice.state_code);
  setInputValue('#f-sgst', invoice.sgst);
  setInputValue('#f-cgst', invoice.cgst);
  invoiceItems = invoice.items.map((item) => ({
    item_name: item.item_name,
    item_sub: item.item_sub,
    po_no: item.po_no,
    hsn: item.hsn,
    qty: item.qty,
    rate: item.rate,
    amount: item.amount,
  }));
  renderItems();
}

function deleteInvoice(invoiceNo) {
  if (!invoiceNo) return;
  if (!confirm(`Delete invoice ${invoiceNo}?`)) return;

  fetch(`/delete/${encodeURIComponent(invoiceNo)}`, { method: 'POST' })
    .then((res) => res.json())
    .then((result) => {
      if (result.success) {
        window.location.reload();
      } else {
        alert(result.message || 'Unable to delete invoice.');
      }
    });
}

function filterHistory() {
  const search = getInputValue('#history-search').toLowerCase();
  document.querySelectorAll('#history-table tbody tr').forEach((row) => {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(search) ? '' : 'none';
  });
}

async function saveSettings() {
  const payload = {
    company_name: getInputValue('#s-company-name'),
    company_address: getInputValue('#s-company-address'),
    company_mobile: getInputValue('#s-company-mobile'),
    company_gstin: getInputValue('#s-company-gstin'),
    state: getInputValue('#s-state'),
    state_code: getInputValue('#s-state-code'),
    bank_name: getInputValue('#s-bank-name'),
    bank_branch: getInputValue('#s-bank-branch'),
    account_number: getInputValue('#s-account-number'),
    ifsc_code: getInputValue('#s-ifsc-code'),
    logo_filename: getInputValue('#s-logo-filename'),
  };

  const response = await fetch('/settings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  const message = document.getElementById('settings-message');
  if (message) {
    message.textContent = data.success ? 'Settings saved successfully.' : data.message || 'Could not save settings.';
  }
}

function getQueryParam(name) {
  const params = new URLSearchParams(window.location.search);
  return params.get(name);
}

window.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('invoice')) {
    newInvoice();
    const invoiceNo = getQueryParam('invoice_no');
    if (invoiceNo) {
      openInvoice(invoiceNo);
    }
    const sgstInput = document.getElementById('f-sgst');
    const cgstInput = document.getElementById('f-cgst');
    if (sgstInput) sgstInput.addEventListener('input', renderInvoiceTotals);
    if (cgstInput) cgstInput.addEventListener('input', renderInvoiceTotals);
  }

  const historyFilter = document.getElementById('history-search');
  if (historyFilter) {
    historyFilter.addEventListener('input', filterHistory);
  }

  const settingsButton = document.getElementById('save-settings-button');
  if (settingsButton) {
    settingsButton.addEventListener('click', saveSettings);
  }
});
