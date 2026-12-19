# AI Procurement Advisor

PE6211 group project for comparing supplier quotations for wholesale buyers.

## Run locally

Install Python 3.9 or newer, then open a terminal in this folder.

macOS or Linux
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Open the local URL shown in the terminal. Press Ctrl+C to stop the app.

## Current scope

The homepage captures purchase requirements and accepts quotation uploads. It also provides a downloadable sample CSV. Quotation extraction, supplier ranking and recommendation results are planned for integration.

## Project files

- `app.py` — Streamlit homepage
- `sample_quotations.csv` — synthetic supplier quotations
- `interface_fields.md` — proposed data fields for module integration
- `product_backlog.md` — English backlog and user stories
- `product_backlog_zh.md` — Chinese reference version
