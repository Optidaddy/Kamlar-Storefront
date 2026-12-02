# Kamlar — Warm Storefront & 6-Agent AI Workforce

Built for **Kamlar** by **Meshlink SOLUTIONS** (`meshlinksolutions@gmail.com`).

## 6 Full-Time AI Employees
1. **Zuri** — Head of Client Concierge
2. **Kofi** — Inventory & Stock Controller
3. **Amara** — Pricing & Growth Strategist
4. **Tariq** — M-Pesa & Ledger Specialist
5. **Nia** — Brand Story & Merchandiser
6. **Baraka** — Logistics & Dispatch Lead

## Local Run (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

## GitHub -> Render Deployment
1. Extract `kamlar-project.zip` in your File Manager / project folder.
2. Push the files inside `kamlar_project` to a GitHub repository.
3. In Render, create a **Web Service** linked to your GitHub repo (`pip install -r requirements.txt` and `uvicorn app:app --host 0.0.0.0 --port $PORT`).
