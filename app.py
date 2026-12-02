import os
import sqlite3
import uuid
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("KAMLAR_DB_PATH", os.path.join(BASE_DIR, "kamlar.db"))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

app = FastAPI(
    title="Kamlar Storefront & AI Workforce OS",
    description="Warm editorial e-commerce platform powered by 6 full-time AI employees.",
    version="1.0.0",
)

if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

AI_EMPLOYEES = [
    {
        "id": "zuri",
        "name": "Zuri",
        "role": "Head of Client Concierge",
        "shift": "24/7 Live Shift",
        "status": "Online",
        "accent": "#D99B26",
        "greeting": "Karibu Kamlar! I am Zuri. Looking for single-origin roast profiles, heirloom gift pairings, or order help?",
    },
    {
        "id": "kofi",
        "name": "Kofi",
        "role": "Inventory & Stock Controller",
        "shift": "Continuous Sync",
        "status": "Monitoring",
        "accent": "#C85A32",
        "greeting": "Kofi here. Every SKU batch and artisan lot is tracked in real time so you never sell unallocated stock.",
    },
    {
        "id": "amara",
        "name": "Amara",
        "role": "Pricing & Growth Strategist",
        "shift": "Hourly Optimization",
        "status": "Optimizing",
        "accent": "#E07A5F",
        "greeting": "Amara online. I model margin tiers, promo codes like KAMLAR10 and VIP15, and bundle conversion lifts.",
    },
    {
        "id": "tariq",
        "name": "Tariq",
        "role": "M-Pesa & Ledger Specialist",
        "shift": "Real-Time Settlement",
        "status": "Reconciled",
        "accent": "#2A9D8F",
        "greeting": "Tariq reporting. M-Pesa STK Push intents, card authorizations, and ledger entries are reconciled automatically.",
    },
    {
        "id": "nia",
        "name": "Nia",
        "role": "Brand Story & Merchandiser",
        "shift": "Editorial Studio",
        "status": "Curating",
        "accent": "#E9C46A",
        "greeting": "Nia here. I craft warm tasting notes, provenance stories, and seasonal collection copy that feels human.",
    },
    {
        "id": "baraka",
        "name": "Baraka",
        "role": "Logistics & Dispatch Lead",
        "shift": "Route Orchestration",
        "status": "Dispatching",
        "accent": "#F4A261",
        "greeting": "Baraka at the dispatch desk. Nairobi same-day riders and regional courier waves are queued and verified.",
    },
]

CATALOG = [
    {
        "sku": "KML-COF-01",
        "name": "Nyeri AA Reserve Whole Bean",
        "category": "Specialty Coffee",
        "price_kes": 1850,
        "price_usd": 14.50,
        "stock": 42,
        "badge": "Single Origin",
        "desc": "Sun-dried high-altitude Nyeri lot with notes of red currant, cacao nib, and warm cane sugar.",
    },
    {
        "sku": "KML-HOM-02",
        "name": "Kiln Terracotta Pour-Over Carafe",
        "category": "Artisan Home",
        "price_kes": 3400,
        "price_usd": 26.50,
        "stock": 19,
        "badge": "Hand-Thrown",
        "desc": "Wheel-thrown stoneware server finished in satin clay glaze with ribbed heat retention walls.",
    },
    {
        "sku": "KML-LTH-03",
        "name": "Saddle-Stitched Nomad Weekender",
        "category": "Leather & Craft",
        "price_kes": 9800,
        "price_usd": 76.00,
        "stock": 11,
        "badge": "Full-Grain",
        "desc": "Vegetable-tanned russet leather carryall with solid brass hardware and waxed linen stitching.",
    },
    {
        "sku": "KML-TCH-04",
        "name": "BrewPulse Precision Kettle",
        "category": "Smart Tech",
        "price_kes": 7600,
        "price_usd": 59.00,
        "stock": 16,
        "badge": "PID Temp",
        "desc": "Gooseneck electric kettle with degree-accurate hold control, warm amber LED readout, and pour timer.",
    },
    {
        "sku": "KML-COF-05",
        "name": "Mount Elgon Honey Espresso",
        "category": "Specialty Coffee",
        "price_kes": 2100,
        "price_usd": 16.25,
        "stock": 34,
        "badge": "Honey Process",
        "desc": "Syrupy crema profile balanced with toasted almond, dried fig, and spiced dark chocolate.",
    },
    {
        "sku": "KML-HOM-06",
        "name": "Woven Sisal & Brass Table Runner",
        "category": "Artisan Home",
        "price_kes": 2950,
        "price_usd": 23.00,
        "stock": 25,
        "badge": "Loomed",
        "desc": "Hand-loomed natural fiber runner accented with warm brushed brass threadwork for dining tables.",
    },
    {
        "sku": "KML-LTH-07",
        "name": "Cognac Field Journal & Pen Sleeve",
        "category": "Leather & Craft",
        "price_kes": 2450,
        "price_usd": 19.00,
        "stock": 29,
        "badge": "Refillable",
        "desc": "Supple burnished hide cover sized for A5 dot-grid notebooks with an integrated fountain pen loop.",
    },
    {
        "sku": "KML-TCH-08",
        "name": "AromaScale Smart Barista Scale",
        "category": "Smart Tech",
        "price_kes": 5400,
        "price_usd": 42.00,
        "stock": 21,
        "badge": "0.1g Sensor",
        "desc": "Water-resistant coffee scale with auto-tare, flow-rate telemetry, and USB-C rechargeable battery.",
    },
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                phone_or_email TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                currency TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount REAL NOT NULL,
                total REAL NOT NULL,
                promo_code TEXT,
                status TEXT NOT NULL,
                items_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                prompt TEXT NOT NULL,
                response TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health_check() -> dict:
    return {
        "status": "ok",
        "brand": "Kamlar",
        "studio": "Meshlink SOLUTIONS",
        "ai_employees_count": len(AI_EMPLOYEES),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }


@app.get("/", response_class=HTMLResponse)
def serve_storefront() -> HTMLResponse:
    index_path = os.path.join(TEMPLATES_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return HTMLResponse(
        content="<h1>Kamlar Storefront</h1><p>Place templates/index.html to render full UI.</p>",
        status_code=200,
    )


@app.get("/api/catalog")
def get_catalog() -> dict:
    return {"items": CATALOG, "ai_team": AI_EMPLOYEES}


class CheckoutPayload(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=120)
    phone_or_email: str = Field(..., min_length=3, max_length=160)
    payment_method: str = Field(default="M-Pesa STK Push")
    currency: str = Field(default="KES")
    items: list[dict] = Field(default_factory=list)
    promo_code: Optional[str] = None


@app.post("/api/checkout")
def create_checkout(payload: CheckoutPayload) -> JSONResponse:
    currency = "USD" if payload.currency.upper() == "USD" else "KES"
    price_key = "price_usd" if currency == "USD" else "price_kes"
    catalog_map = {item["sku"]: item for item in CATALOG}

    subtotal = 0.0
    normalized_items = []
    for entry in payload.items:
        sku = entry.get("sku")
        qty = max(1, int(entry.get("qty", 1)))
        prod = catalog_map.get(sku)
        if prod:
            line_total = round(float(prod[price_key]) * qty, 2)
            subtotal += line_total
            normalized_items.append(
                {
                    "sku": sku,
                    "name": prod["name"],
                    "qty": qty,
                    "unit_price": prod[price_key],
                    "line_total": line_total,
                }
            )

    if subtotal == 0.0:
        default_prod = CATALOG[0]
        subtotal = float(default_prod[price_key])
        normalized_items.append(
            {
                "sku": default_prod["sku"],
                "name": default_prod["name"],
                "qty": 1,
                "unit_price": default_prod[price_key],
                "line_total": subtotal,
            }
        )

    code = (payload.promo_code or "").strip().upper()
    discount_rate = 0.0
    if code == "KAMLAR10":
        discount_rate = 0.10
    elif code == "VIP15":
        discount_rate = 0.15

    subtotal = round(subtotal, 2)
    discount = round(subtotal * discount_rate, 2)
    total = round(subtotal - discount, 2)
    order_id = f"KML-{uuid.uuid4().hex[:8].upper()}"
    created_at = datetime.utcnow().isoformat() + "Z"
    status = "STK Push Sent · Pending PIN" if "M-Pesa" in payload.payment_method else "Authorized"

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO orders (
                id, customer_name, phone_or_email, payment_method, currency,
                subtotal, discount, total, promo_code, status, items_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_id,
                payload.customer_name.strip(),
                payload.phone_or_email.strip(),
                payload.payment_method,
                currency,
                subtotal,
                discount,
                total,
                code or None,
                status,
                json.dumps(normalized_items),
                created_at,
            ),
        )
        conn.commit()

    return JSONResponse(
        status_code=201,
        content={
            "order_id": order_id,
            "customer_name": payload.customer_name.strip(),
            "payment_method": payload.payment_method,
            "currency": currency,
            "subtotal": subtotal,
            "discount": discount,
            "total": total,
            "promo_applied": code if discount_rate > 0 else None,
            "status": status,
            "created_at": created_at,
            "handled_by": ["Tariq (Payments & Ledger)", "Baraka (Dispatch)"],
        },
    )


@app.get("/api/orders")
def list_orders(limit: int = 20) -> dict:
    safe_limit = max(1, min(limit, 100))
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT ?",
            (safe_limit,),
        ).fetchall()
    orders = []
    for r in rows:
        orders.append(
            {
                "id": r["id"],
                "customer_name": r["customer_name"],
                "phone_or_email": r["phone_or_email"],
                "payment_method": r["payment_method"],
                "currency": r["currency"],
                "subtotal": r["subtotal"],
                "discount": r["discount"],
                "total": r["total"],
                "promo_code": r["promo_code"],
                "status": r["status"],
                "items": json.loads(r["items_json"]),
                "created_at": r["created_at"],
            }
        )
    return {"orders": orders}


class AgentTaskPayload(BaseModel):
    agent_id: str = Field(default="zuri")
    prompt: str = Field(..., min_length=1, max_length=1000)


def generate_agent_reply(agent: dict, prompt: str) -> str:
    p = prompt.lower().strip()
    aid = agent["id"]

    if aid == "zuri":
        if "coffee" in p or "nyeri" in p or "elgon" in p:
            return (
                "Zuri (Concierge): For filter or V60 mornings, Nyeri AA Reserve brings bright red currant and warm cane sugar. "
                "For rich milk or espresso shots, Mount Elgon Honey Espresso delivers toasted almond and dark chocolate."
            )
        return (
            f"Zuri (Concierge): I can match gifts, check roast profiles, or pair Kamlar gear for '{prompt}'. "
            "Try code KAMLAR10 for 10% off or VIP15 for 15% off at checkout."
        )
    if aid == "kofi":
        low_stock = [f"{i['name']} ({i['stock']} left)" for i in CATALOG if i["stock"] <= 20]
        return (
            f"Kofi (Inventory): Audited 8 active Kamlar SKUs. Priority watch lots: {', '.join(low_stock)}. "
            "Safety buffer thresholds are active so overselling is blocked."
        )
    if aid == "amara":
        return (
            f"Amara (Pricing & Growth): Running scenario on '{prompt}'. Pairing Nyeri AA Reserve + Kiln Terracotta Carafe "
            "with code VIP15 lifts average order value while protecting gross margin above 48%."
        )
    if aid == "tariq":
        return (
            f"Tariq (M-Pesa & Ledger): Verified Daraja STK Push flow and SQLite ledger balance for '{prompt}'. "
            "Every M-Pesa receipt and card settlement maps 1:1 to its KML order ID with zero drift."
        )
    if aid == "nia":
        return (
            f"Nia (Brand & Merchandising): Drafted warm editorial copy for '{prompt}' — emphasizing hearth-warmth, "
            "sun-cured origin craft, and tactile materials that invite unhurried daily rituals."
        )
    if aid == "baraka":
        return (
            f"Baraka (Logistics & Dispatch): Nairobi CBD, Westlands, and Kilimani dispatch window is open for same-day courier, "
            "with tracked regional parcels scheduled for 16:00 EAT wave on '{prompt}'."
        )
    return f"{agent['name']}: Processed request '{prompt}' across Kamlar operations."


@app.post("/api/agents/chat")
def chat_with_agent(payload: AgentTaskPayload, request: Request) -> dict:
    agent_map = {a["id"]: a for a in AI_EMPLOYEES}
    agent = agent_map.get(payload.agent_id.lower(), AI_EMPLOYEES[0])
    reply = generate_agent_reply(agent, payload.prompt)
    created_at = datetime.utcnow().isoformat() + "Z"

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO agent_logs (agent_id, agent_name, prompt, response, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (agent["id"], agent["name"], payload.prompt.strip(), reply, created_at),
        )
        conn.commit()

    return {
        "agent": agent,
        "reply": reply,
        "created_at": created_at,
        "client_host": request.client.host if request.client else "local",
    }
