# Viraaj Construction Invoice System

A local Flask-based invoicing app with SQLite storage and Excel sync.

## Setup on Windows

1. Open PowerShell or Command Prompt in the project folder.
2. Create the virtual environment:
   ```powershell
   python -m venv viraaj_invoice
   ```
3. Activate the virtual environment:
   ```powershell
   .\viraaj_invoice\Scripts\activate
   ```
4. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
5. Run the application:
   ```powershell
   python app.py
   ```

## Launcher

Use `run_viraaj_invoice.bat` to create the virtual environment if needed, install dependencies, start the server, and open the browser.

## Notes

- The app stores data in `instance/invoices.db`.
- Excel sync output is mirrored to `data/invoice_history.xlsx`.
- The default company logo path is `static/images/logo.png`.
