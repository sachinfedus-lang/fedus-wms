# app.py — Feory WMS: FEDUS Warehouse Management System
# Single-file Streamlit app  |  streamlit run app.py
#
# ── GOOGLE SHEETS SYNC SETUP ────────────────────────────────────────────────
# This app uses a Google Sheet as a shared database so all users (Raju, Anita,
# etc.) see each other's updates in real-time.
#
# ONE-TIME SETUP (takes ~10 minutes):
#
# STEP 1 — Create a Google Service Account
#   a. Go to https://console.cloud.google.com
#   b. Create a new project (or use existing)
#   c. Enable "Google Sheets API" and "Google Drive API"
#   d. Go to "Credentials" → "Create Credentials" → "Service Account"
#   e. Give it any name (e.g. "feory-wms")
#   f. Click the service account → "Keys" tab → "Add Key" → JSON
#   g. Download the JSON file — keep it safe, treat it like a password
#
# STEP 2 — Create the Google Sheet
#   a. Go to https://sheets.google.com → create a new blank sheet
#   b. Name it "Feory WMS Data" (or anything)
#   c. Copy the Sheet ID from the URL:
#      https://docs.google.com/spreadsheets/d/THIS_IS_THE_ID/edit
#   d. Share the sheet with the service account email
#      (looks like: feory-wms@your-project.iam.gserviceaccount.com)
#      Give it "Editor" access
#
# STEP 3 — Add secrets to Streamlit
#   Create a file at .streamlit/secrets.toml with this content:
#
#   sheet_id = "paste-your-sheet-id-here"
#
#   [gcp_service_account]
#   type = "service_account"
#   project_id = "your-project-id"
#   private_key_id = "..."
#   private_key = "-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----\n"
#   client_email = "feory-wms@your-project.iam.gserviceaccount.com"
#   client_id = "..."
#   auth_uri = "https://accounts.google.com/o/oauth2/auth"
#   token_uri = "https://oauth2.googleapis.com/token"
#   auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
#   client_x509_cert_url = "..."
#
#   (Copy all values directly from the downloaded JSON file)
#
#   For Streamlit Community Cloud: paste the same content in the
#   "Secrets" section of your app's settings page.
#
# STEP 4 — Deploy
#   Push app.py + requirements.txt to GitHub, connect to Streamlit Cloud.
#   On first run, the app writes seed data to the Sheet automatically.
# ────────────────────────────────────────────────────────────────────────────

import streamlit as st
import pandas as pd
import json
import random
import string
from datetime import date, datetime

# ── Try to import gspread (graceful fallback if not installed / not configured)
try:
    import gspread
    from google.oauth2.service_account import Credentials
    GSHEETS_AVAILABLE = True
except ImportError:
    GSHEETS_AVAILABLE = False

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Feory WMS — FEDUS",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
#  DARK THEME CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&display=swap');
html, body, .stApp { background:#0C0A09 !important; font-family:'Outfit',sans-serif; }
section[data-testid="stSidebar"] { background:#0F0E0D !important; border-right:1px solid #1C1917; }
section[data-testid="stSidebar"] * { color:#D6D3D1 !important; }
h1,h2,h3,h4 { color:#FAFAF9 !important; }
p,.stMarkdown p { color:#A8A29E; }
hr { border-color:#292524 !important; }
.stTextInput input,.stNumberInput input,.stDateInput input {
    background:#292524 !important; border:1.5px solid #3C3836 !important;
    color:#FAFAF9 !important; border-radius:8px !important; }
.stSelectbox > div > div {
    background:#292524 !important; border:1.5px solid #3C3836 !important;
    color:#FAFAF9 !important; border-radius:8px !important; }
.stTextArea textarea {
    background:#292524 !important; border:1.5px solid #3C3836 !important;
    color:#FAFAF9 !important; border-radius:8px !important; }
[data-testid="metric-container"] {
    background:#1C1917 !important; border:1px solid #292524;
    border-radius:12px; padding:14px 16px; }
[data-testid="stMetricLabel"] p { color:#78716C !important; font-size:11px !important; font-weight:700 !important; }
[data-testid="stMetricValue"] { color:#FAFAF9 !important; }
.streamlit-expanderHeader {
    background:#1C1917 !important; border:1px solid #292524 !important;
    color:#FAFAF9 !important; border-radius:8px; }
.streamlit-expanderContent { background:#1C1917 !important; border:1px solid #292524 !important; }
.stDataFrame { background:#1C1917 !important; }
[data-testid="stForm"] { background:#1C1917; border:1px solid #292524; border-radius:12px; padding:16px; }
.stButton > button { border-radius:8px; font-weight:700; font-family:'Outfit',sans-serif; }
[data-testid="stTabs"] button { color:#78716C !important; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#FAFAF9 !important; border-bottom-color:#E11D48 !important; }
.fc { background:#1C1917; border:1px solid #292524; border-radius:12px; padding:14px 16px; margin-bottom:10px; }
.tag { display:inline-block; padding:2px 10px; border-radius:20px; font-size:11px; font-weight:700; white-space:nowrap; }
.section-label { font-size:13px; font-weight:800; color:#E7E5E4; border-left:3px solid #E11D48; padding-left:8px; margin:14px 0 10px; }
.sync-ok  { background:#16A34A18; border:1px solid #16A34A44; border-radius:7px; padding:5px 10px; font-size:11px; color:#86EFAC; font-weight:600; }
.sync-off { background:#D9770618; border:1px solid #D9770644; border-radius:7px; padding:5px 10px; font-size:11px; color:#FDE68A; font-weight:600; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════
PLATFORMS      = ["Blinkit","Instamart","Amazon","Flipkart","Meesho","Zepto","Direct"]
PLATFORM_COLOR = {"Blinkit":"#F9DD02","Instamart":"#00B140","Amazon":"#FF9900",
                  "Flipkart":"#2874F0","Meesho":"#9B26AF","Zepto":"#8B3DFF","Direct":"#16A34A"}
PLATFORM_ICON  = {"Blinkit":"🟡","Instamart":"🟢","Amazon":"🟠",
                  "Flipkart":"🔵","Meesho":"🟣","Zepto":"🟣","Direct":"🏭"}
ROLES          = ["Admin","Picker","Packer","QC","Scanner","Dispatch","Purchasing","Receiver"]
ROLE_COLOR     = {"Admin":"#E11D48","Picker":"#2563EB","Packer":"#16A34A","QC":"#F59E0B",
                  "Scanner":"#0891B2","Dispatch":"#9333EA","Purchasing":"#D97706","Receiver":"#06B6D4"}
CATEGORIES     = ["Power Cable","HDMI Cable","LAN Cable","Extension Cable",
                  "Display Cable","USB Cable","Audio Cable","Accessories","Other"]
SHIP_FLOW      = ["Pending","Picking","Picked","QC","QC Passed","Packing","Packed","Scanned","Dispatched"]
SC             = {"Pending":"#EA580C","Picking":"#3B82F6","Picked":"#2563EB","QC":"#F59E0B",
                  "QC Passed":"#84CC16","Packing":"#D97706","Packed":"#16A34A",
                  "Scanned":"#0891B2","Dispatched":"#9333EA"}
PC             = {"Urgent":"#DC2626","High":"#EA580C","Medium":"#2563EB","Low":"#6B7280"}
RO_TYPES       = ["Seller Hub STO","Instamart PO","Direct PO","Manual"]
COND_OPTS      = ["Good","Damaged","Partial","Rejected"]

# Keys we persist to Google Sheets (one row per key in the sheet)
PERSIST_KEYS   = ["ships", "pos", "products", "cartons", "grns", "employees"]


# ══════════════════════════════════════════════════════════════════════════════
#  GOOGLE SHEETS LAYER
#  The sheet is used as a simple key-value store:
#    Column A = key name  (e.g. "ships")
#    Column B = JSON blob (e.g. "[{...}, {...}]")
#  One row per key.  That's it.
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_resource(show_spinner=False)
def _get_sheet():
    """
    Returns the first worksheet of the configured Google Sheet.
    Cached as a resource so we reuse the same connection across reruns.
    Returns None if gspread is not available or secrets are not configured.
    """
    if not GSHEETS_AVAILABLE:
        return None
    try:
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        creds  = Credentials.from_service_account_info(
            st.secrets["gcp_service_account"], scopes=scopes
        )
        client = gspread.authorize(creds)
        sheet  = client.open_by_key(st.secrets["sheet_id"]).sheet1
        return sheet
    except Exception:
        return None


def gs_read(key: str, default):
    """
    Read a value from Google Sheets by key.
    Returns `default` if the key doesn't exist or Sheets isn't configured.
    """
    sheet = _get_sheet()
    if sheet is None:
        return default
    try:
        cell = sheet.find(key, in_column=1)
        if cell:
            raw = sheet.cell(cell.row, 2).value
            return json.loads(raw) if raw else default
    except Exception:
        pass
    return default


def gs_write(key: str, value) -> None:
    """
    Write a value to Google Sheets by key.
    Creates the row if it doesn't exist; updates it if it does.
    Silently fails if Sheets isn't configured (data stays in session_state).
    """
    sheet = _get_sheet()
    if sheet is None:
        return
    try:
        blob = json.dumps(value, ensure_ascii=False)
        cell = sheet.find(key, in_column=1)
        if cell:
            sheet.update_cell(cell.row, 2, blob)
        else:
            sheet.append_row([key, blob])
    except Exception:
        pass


def gs_save(key: str) -> None:
    """Convenience: write session_state[key] to Sheets."""
    gs_write(key, st.session_state[key])


def sheets_configured() -> bool:
    return _get_sheet() is not None


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def gen_id(prefix="ID"):
    return prefix + "".join(random.choices(string.ascii_uppercase + string.digits, k=5))

def get_ts():
    return datetime.now().strftime("%d %b %Y, %I:%M %p")

def today():
    return date.today().isoformat()

def fmt_inr(n):
    try:
        return f"₹{int(float(n)):,}"
    except Exception:
        return f"₹{n}"

def plat_badge(p):
    c  = PLATFORM_COLOR.get(p, "#888")
    ic = PLATFORM_ICON.get(p, "")
    return f'<span class="tag" style="background:{c}22;color:{c};">{ic} {p}</span>'

def status_badge(s, color_map=None):
    cm = color_map or SC
    c  = cm.get(s, "#888")
    return f'<span class="tag" style="background:{c}22;color:{c};">{s}</span>'

def find_product(code):
    for p in st.session_state.products:
        if code and (p["sku"] == code or p.get("itemCode") == code
                     or p.get("upc") == code or p["id"] == code):
            return p
    return None

def do_status(ship_id, new_status, extra=None):
    """Update a shipment's status, append history, and sync to Sheets."""
    user = st.session_state.user
    for i, s in enumerate(st.session_state.ships):
        if s["id"] == ship_id:
            updated = {**s, "status": new_status}
            if extra:
                updated.update(extra)
            if new_status == "Picking":    updated["picker"]    = user["name"]
            if new_status == "Packed":     updated["packer"]    = user["name"]
            if new_status in ("QC","QC Passed"): updated["qcBy"] = user["name"]
            if new_status == "Scanned":    updated["scannedBy"] = user["name"]
            if new_status == "Dispatched":
                updated["tracking"] = "FED" + str(random.randint(10**8, 10**9))
            hist = list(updated.get("history", []))
            hist.append({"a": new_status, "by": user["name"], "t": get_ts()})
            updated["history"] = hist
            st.session_state.ships[i] = updated
            break
    gs_save("ships")   # ← sync to Google Sheets immediately


# ══════════════════════════════════════════════════════════════════════════════
#  SEED DATA
# ══════════════════════════════════════════════════════════════════════════════
SEED_USERS = [
    {"id":1,"name":"Arjun Sharma","username":"admin","password":"fedus@123",
     "role":"Admin","avatar":"AS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":2,"name":"Raju Kumar","username":"picker1","password":"pick@1",
     "role":"Picker","avatar":"RK","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":3,"name":"Anita Singh","username":"packer1","password":"pack@1",
     "role":"Packer","avatar":"AS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":4,"name":"Mohit Sharma","username":"qc1","password":"qc@1",
     "role":"QC","avatar":"MS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":5,"name":"Rahul Verma","username":"scanner1","password":"scan@1",
     "role":"Scanner","avatar":"RV","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":6,"name":"Deepak Mishra","username":"dispatch","password":"disp@1",
     "role":"Dispatch","avatar":"DM","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":7,"name":"Suresh Gupta","username":"purchase","password":"buy@123",
     "role":"Purchasing","avatar":"SG","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":8,"name":"Kavita Sharma","username":"receiver1","password":"recv@1",
     "role":"Receiver","avatar":"KS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
]

SEED_PRODUCTS = [
    {"id":"P001","sku":"FED-PC001","itemCode":"10211091","upc":"20054624",
     "name":"Fedus 3 Pin AC Desktop C-13 Power Cord (Box) [PC001]",
     "category":"Power Cable","hsn":"85444299","available":600,"reserved":428,
     "location":"A1-R1","supplier":"CPU TECH","mrp":999,"cost":99.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P002","sku":"FED-PC006","itemCode":"10223257","upc":"20054632",
     "name":"Fedus 3 Pin AC Laptop Power Cord Cable Black (Box) [PC006]",
     "category":"Power Cable","hsn":"85444299","available":200,"reserved":34,
     "location":"A1-R2","supplier":"CPU TECH","mrp":499,"cost":79.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P003","sku":"FED-HDMI-ARC","itemCode":"10278446","upc":"20719588",
     "name":"Tech-X 2.0 Arc HDMI Cable (Box)",
     "category":"HDMI Cable","hsn":"85444920","available":300,"reserved":80,
     "location":"B1-R1","supplier":"CPU TECH","mrp":499,"cost":99.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P004","sku":"FED-EXT-10A","itemCode":"10262322","upc":"20719197",
     "name":"Fedus 10A Power Extension Cable (Box)",
     "category":"Extension Cable","hsn":"85444220","available":150,"reserved":40,
     "location":"B2-R1","supplier":"CPU TECH","mrp":999,"cost":249.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P005","sku":"FED-CAT6","itemCode":"10285965","upc":"20719496",
     "name":"Fedus Cat6 Ultra Fast LAN Ethernet Data Cable (Packet)",
     "category":"LAN Cable","hsn":"85441990","available":200,"reserved":34,
     "location":"C1-R1","supplier":"CPU TECH","mrp":499,"cost":99.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P006","sku":"FED-2PIN","itemCode":"10279088","upc":"20719243",
     "name":"Fedus 2 Pin Power Plug Extension Cable (Box)",
     "category":"Extension Cable","hsn":"85044090","available":100,"reserved":22,
     "location":"C2-R1","supplier":"CPU TECH","mrp":499,"cost":69.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P007","sku":"FED-DP-4K","itemCode":"10285487","upc":"20719427",
     "name":"Fedus 4K DisplayPort to DisplayPort Cable (Box)",
     "category":"Display Cable","hsn":"85441990","available":80,"reserved":10,
     "location":"D1-R1","supplier":"CPU TECH","mrp":999,"cost":399.0,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P008","sku":"FED-HDMI-IM","itemCode":"747270","upc":"",
     "name":"Fedus TECH-X ARCUS HDMI 2.0 Cable 1.5M",
     "category":"HDMI Cable","hsn":"85444220","available":500,"reserved":96,
     "location":"B1-R2","supplier":"CPU TECH","mrp":499,"cost":143.49,
     "qcVideo":"","packingVideo":"","notes":"","status":"Active"},
]

SEED_POS = [
    {"id":"43886110011939","roType":"Seller Hub STO","platform":"Blinkit","sellerNo":"65487",
     "date":"2026-03-16","expectedDelivery":"2026-04-15","expiryDate":"2026-04-15",
     "destination":"BCPL - Pune P3 Feeder Warehouse",
     "destinationFull":"Gate No - 415, Nighoje, Khed Pune 410501",
     "buyerGST":"27AAFCG9846E1ZB","sellerGST":"07AUSPM5246Q1ZN",
     "spocName":"Chandan Sharma","spocPhone":"8766358781",
     "status":"Pending","totalQty":237,"grandTotal":22783,
     "taxableValue":19307.63,"igst":3475.37,"createdBy":"Admin",
     "items":[
         {"itemCode":"10211091","sku":"FED-PC001","upc":"20054624",
          "name":"Fedus 3 Pin AC Desktop C-13 Power Cord (Box) [PC001]",
          "hsn":"85444299","qty":203,"mrp":999,"baseCost":99,
          "taxableValue":17033.05,"igstRate":18,"igstAmt":3065.95,"total":20097},
         {"itemCode":"10223257","sku":"FED-PC006","upc":"20054632",
          "name":"Fedus 3 Pin AC Laptop Power Cord Cable (Black) (Box) [PC006]",
          "hsn":"85444299","qty":34,"mrp":499,"baseCost":79,
          "taxableValue":2274.58,"igstRate":18,"igstAmt":409.42,"total":2686},
     ]},
    {"id":"MBIPO359587","roType":"Instamart PO","platform":"Instamart","sellerNo":"65487",
     "date":"2026-03-17","expectedDelivery":"2026-04-05","expiryDate":"2026-04-08",
     "destination":"BLR IM1",
     "destinationFull":"Scootsy Logistics, Survey no 95/2, Anugondanahalli, Bangalore 562114",
     "buyerGST":"29AAVCS1691R1Z1","sellerGST":"07AUSPM5246Q1ZN",
     "spocName":"—","spocPhone":"—","status":"In Progress",
     "totalQty":96,"grandTotal":16254.55,"taxableValue":13775.04,"igst":2479.51,
     "createdBy":"Admin",
     "items":[
         {"itemCode":"747270","sku":"FED-HDMI-IM","upc":"",
          "name":"Fedus TECH-X ARCUS HDMI 2.0 Cable 1.5M",
          "hsn":"85444220","qty":96,"mrp":499,"baseCost":143.49,
          "taxableValue":13775.04,"igstRate":18,"igstAmt":2479.51,"total":16254.55},
     ]},
]

SEED_SHIPS = [
    {"id":"SHP-BLK001","poId":"MBIPO359587","platform":"Instamart",
     "sku":"FED-HDMI-IM","itemCode":"747270","upc":"",
     "product":"Fedus TECH-X ARCUS HDMI 2.0 Cable 1.5M",
     "qty":96,"status":"Pending","priority":"High",
     "picker":"","packer":"","qcBy":"","scannedBy":"","cartonId":"",
     "createdOn":"2026-03-17","location":"B1-R2","tracking":"","mrp":499,
     "destination":"BLR IM1","labelPrinted":False,
     "history":[{"a":"Created from PO MBIPO359587","by":"Admin","t":"Mar 17, 4:19 PM"}]},
]


# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE INIT
#
#  Load order for each key:
#    1. Already in session_state this session → keep it (mid-session changes)
#    2. Google Sheets has data             → load from Sheets  (cross-user sync)
#    3. Neither                            → write Seed data to Sheets + use it
# ══════════════════════════════════════════════════════════════════════════════
def init_state():
    SEEDS = {
        "products":  [p.copy() for p in SEED_PRODUCTS],
        "pos":       [p.copy() for p in SEED_POS],
        "ships":     [s.copy() for s in SEED_SHIPS],
        "cartons":   [],
        "grns":      [],
        "employees": [u.copy() for u in SEED_USERS if u["role"] != "Admin"],
    }

    # Only load from Sheets once per browser session (flag: _gs_loaded)
    if "_gs_loaded" not in st.session_state:
        for key in PERSIST_KEYS:
            sheet_val = gs_read(key, None)
            if sheet_val is not None:
                # Sheets has data → use it
                st.session_state[key] = sheet_val
            else:
                # First-ever run → seed Sheets with default data
                st.session_state[key] = SEEDS[key]
                gs_write(key, SEEDS[key])
        st.session_state["_gs_loaded"] = True

    # UI-only state (never persisted — fine to reset each session)
    ui_defaults = {
        "user":           None,
        "page":           "dashboard",
        "po_n_items":     1,
        "show_po_form":   False,
        "show_ship_form": False,
        "edit_product":   None,
        "show_prod_form": False,
        "active_carton":  None,
        "scan_log":       [],
    }
    for k, v in ui_defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ══════════════════════════════════════════════════════════════════════════════
#  LOGIN
# ══════════════════════════════════════════════════════════════════════════════
def page_login():
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        st.markdown("""
        <div style="text-align:center;padding:30px 0 24px;">
            <div style="background:linear-gradient(135deg,#E11D48,#9333EA);width:56px;height:56px;
                border-radius:14px;display:inline-flex;align-items:center;justify-content:center;
                font-size:28px;color:#fff;font-weight:900;margin-bottom:10px;">F</div>
            <div style="font-size:28px;font-weight:900;color:#FAFAF9;letter-spacing:-1px;">Feory</div>
            <div style="font-size:11px;color:#57534E;letter-spacing:2px;">FEDUS INVENTORY SYSTEM</div>
            <div style="color:#57534E;font-size:12px;margin-top:5px;">Smart Warehouse. Smart Execution.</div>
        </div>""", unsafe_allow_html=True)

        sync_status = "✅ Google Sheets connected — data syncs across all users" if sheets_configured() \
                      else "⚠️ Google Sheets not configured — data is local to this session only"
        css_class   = "sync-ok" if sheets_configured() else "sync-off"
        st.markdown(f'<div class="{css_class}" style="text-align:center;margin-bottom:14px;">{sync_status}</div>',
                    unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="username daalo")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            if st.form_submit_button("Login →", use_container_width=True, type="primary"):
                user = next((u for u in SEED_USERS
                             if u["username"] == username and u["password"] == password), None)
                if user:
                    st.session_state.user = user
                    st.session_state.page = {
                        "Admin":"dashboard","Picker":"pick","Packer":"pack","QC":"qc",
                        "Scanner":"bscan","Dispatch":"dispatch","Purchasing":"stock","Receiver":"grn",
                    }.get(user["role"], "dashboard")
                    st.rerun()
                else:
                    st.error("Galat username ya password")

        st.markdown("---")
        st.markdown('<div style="font-size:11px;color:#57534E;font-weight:700;letter-spacing:1px;margin-bottom:8px;">DEMO ACCOUNTS</div>',
                    unsafe_allow_html=True)
        demo = [("Admin","admin","fedus@123"),("Picker","picker1","pick@1"),
                ("Packer","packer1","pack@1"),("QC","qc1","qc@1"),
                ("Scanner","scanner1","scan@1"),("Dispatch","dispatch","disp@1")]
        cols = st.columns(3)
        for i, (role, un, pw) in enumerate(demo):
            c = ROLE_COLOR.get(role, "#888")
            with cols[i % 3]:
                st.markdown(f"""<div style="background:{c}18;border:1px solid {c}33;border-radius:8px;
                    padding:8px 10px;margin-bottom:6px;">
                    <div style="color:{c};font-size:11px;font-weight:700;">{role}</div>
                    <div style="color:#57534E;font-size:10px;">{un} / {pw}</div>
                </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
NAV_ITEMS = {
    "Admin":     [("dashboard","⚡","Dashboard"),("pos","📋","PO Manager"),
                  ("shipments","🚚","Shipments"),("grn","📬","GRN / Inbound"),
                  ("products","🏪","Products"),("employees","👥","Employees")],
    "Picker":    [("pick","🧺","Pick List"),("plabel","🏷️","Print Label")],
    "Packer":    [("pack","📦","Packing")],
    "QC":        [("qc","🔍","QC Check")],
    "Scanner":   [("bscan","📷","Barcode Scan"),("carton","📦","Master Carton")],
    "Dispatch":  [("dispatch","🚀","Dispatch")],
    "Purchasing":[("stock","🛒","Stock View")],
    "Receiver":  [("grn","📬","GRN / Inbound"),("inpos","📋","Pending POs")],
}

def render_sidebar():
    user = st.session_state.user
    rc   = ROLE_COLOR.get(user["role"], "#E11D48")

    with st.sidebar:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;padding:4px 0 16px;
            border-bottom:1px solid #1C1917;margin-bottom:14px;">
            <div style="width:34px;height:34px;background:linear-gradient(135deg,#E11D48,#9333EA);
                border-radius:9px;display:flex;align-items:center;justify-content:center;
                font-size:18px;font-weight:900;color:#fff;flex-shrink:0;">F</div>
            <div>
                <div style="font-weight:900;font-size:15px;color:#FAFAF9;letter-spacing:-.5px;">Feory</div>
                <div style="font-size:9px;color:#57534E;">FEDUS WMS v6</div>
            </div>
        </div>""", unsafe_allow_html=True)

        # Sync status indicator
        if sheets_configured():
            st.markdown('<div class="sync-ok">☁️ Sheets synced</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="sync-off">⚠️ Local only</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        for page_id, icon, label in NAV_ITEMS.get(user["role"], []):
            if st.button(f"{icon}  {label}", key=f"nav_{page_id}", use_container_width=True):
                st.session_state.page = page_id
                st.rerun()

        st.markdown("---")
        low_stock = [p for p in st.session_state.products
                     if p["available"] - p.get("reserved",0) < 50]
        if low_stock:
            st.markdown(f'<div style="background:#DC262614;border:1px solid #DC262633;border-radius:7px;'
                        f'padding:5px 10px;font-size:11px;color:#FCA5A5;font-weight:600;margin-bottom:8px;">'
                        f'⚠️ {len(low_stock)} Low Stock Items</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:8px;padding:6px 4px;">
            <div style="width:30px;height:30px;border-radius:50%;background:{rc}22;border:1.5px solid {rc};
                display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;
                color:{rc};flex-shrink:0;">{user["avatar"]}</div>
            <div>
                <div style="font-size:12px;font-weight:700;color:#E7E5E4;">{user["name"]}</div>
                <div style="font-size:10px;color:{rc};font-weight:600;">{user["role"]}</div>
            </div>
        </div>""", unsafe_allow_html=True)

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = "dashboard"
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    ships    = st.session_state.ships
    pos      = st.session_state.pos
    products = st.session_state.products

    st.markdown("### ⚡ Feory Dashboard")

    flow = [
        ("📋","PO",         len([p for p in pos   if p["status"] != "Completed"]),      "#0891B2"),
        ("⏳","Pending",    len([s for s in ships  if s["status"] in ("Pending","Picking")]), "#EA580C"),
        ("🧺","Picked",    len([s for s in ships  if s["status"] == "Picked"]),           "#2563EB"),
        ("🔍","QC",        len([s for s in ships  if s["status"] in ("QC","QC Passed")]), "#F59E0B"),
        ("📦","Packed",    len([s for s in ships  if s["status"] in ("Packing","Packed")]),"#16A34A"),
        ("📷","Scanned",   len([s for s in ships  if s["status"] == "Scanned"]),          "#0891B2"),
        ("🚀","Dispatched",len([s for s in ships  if s["status"] == "Dispatched"]),       "#9333EA"),
    ]
    cols = st.columns(len(flow))
    for col, (icon, label, val, color) in zip(cols, flow):
        with col:
            st.markdown(f"""<div style="background:{color}18;border:1px solid {color}44;border-radius:10px;
                padding:10px;text-align:center;">
                <div style="font-size:18px;">{icon}</div>
                <div style="font-size:22px;font-weight:900;color:{color};line-height:1;">{val}</div>
                <div style="font-size:9px;color:#78716C;margin-top:2px;">{label}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-label">📋 Open POs</div>', unsafe_allow_html=True)
        open_pos = [p for p in pos if p["status"] != "Completed"]
        if not open_pos:
            st.info("All POs complete! ✅")
        for po in open_pos:
            pc = PLATFORM_COLOR.get(po["platform"], "#888")
            st.markdown(f"""<div class="fc" style="border-left:3px solid {pc};">
                <span style="font-weight:900;font-size:14px;color:#FAFAF9;">{po["id"]}</span>
                &nbsp;{plat_badge(po["platform"])}&nbsp;{status_badge(po["status"])}
                <div style="font-size:11px;color:#78716C;margin-top:4px;">
                    📍 {po["destination"]} &nbsp;·&nbsp;
                    📦 <b style="color:#FAFAF9">{po["totalQty"]} units</b> &nbsp;·&nbsp;
                    💰 <b style="color:#16A34A">{fmt_inr(po["grandTotal"])}</b> &nbsp;·&nbsp;
                    🚚 Due <b style="color:#EA580C">{po["expectedDelivery"]}</b>
                </div>
            </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-label">⚠️ Low Stock Alert</div>', unsafe_allow_html=True)
        low = [p for p in products if p["available"] - p.get("reserved",0) < 50]
        if not low:
            st.success("Sab theek hai ✅")
        for p in low:
            real  = p["available"] - p.get("reserved", 0)
            color = "#DC2626" if real <= 10 else "#EA580C"
            st.markdown(f"""<div class="fc">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:700;color:#FAFAF9;">{p["name"][:35]}</div>
                        <div style="font-size:10px;color:#57534E;">{p["sku"]}</div>
                    </div>
                    <div style="font-size:24px;font-weight:900;color:{color};">{real}</div>
                </div>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PO MANAGER
# ══════════════════════════════════════════════════════════════════════════════
def page_po_manager():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 📋 PO Manager")
    total_val = sum(p["grandTotal"] for p in ss.pos)
    c1, c2 = st.columns([3, 1])
    with c1:
        st.markdown(f'<span style="color:#78716C;font-size:13px;">{len(ss.pos)} Purchase Orders &nbsp;·&nbsp; '
                    f'Total: <b style="color:#16A34A">{fmt_inr(total_val)}</b></span>', unsafe_allow_html=True)
    with c2:
        if st.button("+ New PO", type="primary", use_container_width=True):
            ss.show_po_form = not ss.show_po_form
            ss.po_n_items   = 1

    if ss.show_po_form:
        st.markdown("---")
        with st.form("new_po_form"):
            st.markdown("**📋 New Purchase Order**")
            r1 = st.columns(4)
            po_id    = r1[0].text_input("PO / RO Number *", placeholder="43886110011939")
            platform = r1[1].selectbox("Platform", PLATFORMS)
            ro_type  = r1[2].selectbox("RO Type", RO_TYPES)
            po_date  = r1[3].text_input("PO Date", value=today())

            r2 = st.columns(4)
            exp_del   = r2[0].text_input("Expected Delivery", placeholder="2026-04-15")
            dest      = r2[1].text_input("Destination", placeholder="BCPL - Pune P3")
            spoc_name = r2[2].text_input("SPOC Name")
            spoc_ph   = r2[3].text_input("SPOC Phone")

            r3 = st.columns(2)
            buyer_gst  = r3[0].text_input("Buyer GST")
            seller_gst = r3[1].text_input("Seller GST", value="07AUSPM5246Q1ZN")
            dest_full  = st.text_input("Full Address")

            st.markdown("**Items** &nbsp; *(Item Code se auto-fill hoga)*")
            items_data = []
            for i in range(ss.po_n_items):
                st.markdown(f"*Item {i+1}*")
                ic = st.columns([1.5,1.5,1.5,3,0.8,0.9,0.9])
                item_code = ic[0].text_input("Item Code", key=f"ic_{i}")
                sku       = ic[1].text_input("SKU",       key=f"sk_{i}")
                upc       = ic[2].text_input("UPC",       key=f"up_{i}")
                name      = ic[3].text_input("Name",      key=f"nm_{i}")
                qty       = ic[4].number_input("Qty",     key=f"qt_{i}", min_value=1, value=1)
                mrp       = ic[5].number_input("MRP",     key=f"mr_{i}", min_value=0, value=0)
                cost      = ic[6].number_input("Cost",    key=f"cs_{i}", min_value=0.0, value=0.0, step=0.01)
                items_data.append({"itemCode":item_code,"sku":sku,"upc":upc,"name":name,
                                   "qty":int(qty),"mrp":float(mrp),"baseCost":float(cost),"hsn":"85444299"})

            btn1, btn2, btn3 = st.columns([1,1,3])
            add_item = btn1.form_submit_button("+ Add Item")
            save_po  = btn2.form_submit_button("✅ Save PO", type="primary")
            cancel   = btn3.form_submit_button("Cancel")

            if add_item:
                ss.po_n_items += 1
                st.rerun()
            if cancel:
                ss.show_po_form = False; ss.po_n_items = 1; st.rerun()
            if save_po:
                if not po_id:
                    st.error("PO ID required")
                else:
                    items_final = []
                    for it in items_data:
                        if not it["name"] and not it["itemCode"]: continue
                        base = it["qty"] * it["baseCost"]
                        it.update({"taxableValue":round(base,2),"igstRate":18,
                                   "igstAmt":round(base*0.18,2),"total":round(base*1.18,2)})
                        items_final.append(it)
                        if it["itemCode"] and not find_product(it["itemCode"]):
                            ss.products.append({
                                "id":gen_id("P"),"sku":it["sku"] or it["itemCode"],
                                "itemCode":it["itemCode"],"upc":it["upc"],"name":it["name"],
                                "category":"Other","hsn":it["hsn"],"available":0,"reserved":0,
                                "location":"","supplier":"CPU TECH","mrp":it["mrp"],
                                "cost":it["baseCost"],"qcVideo":"","packingVideo":"","notes":"","status":"Active"
                            })
                            gs_save("products")   # ← sync products

                    new_po = {"id":po_id,"roType":ro_type,"platform":platform,"date":po_date,
                              "expectedDelivery":exp_del,"destination":dest,"destinationFull":dest_full,
                              "sellerGST":seller_gst,"buyerGST":buyer_gst,"spocName":spoc_name,
                              "spocPhone":spoc_ph,"status":"Pending",
                              "totalQty":    sum(x["qty"] for x in items_final),
                              "grandTotal":  round(sum(x["total"] for x in items_final),2),
                              "taxableValue":round(sum(x["taxableValue"] for x in items_final),2),
                              "igst":        round(sum(x["igstAmt"] for x in items_final),2),
                              "items":items_final,"createdBy":user["name"]}
                    ss.pos.insert(0, new_po)
                    gs_save("pos")                # ← sync POs

                    ss.show_po_form = False; ss.po_n_items = 1
                    st.success(f"✅ PO saved: {po_id}")
                    st.rerun()

    for po in ss.pos:
        pc = PLATFORM_COLOR.get(po["platform"], "#888")
        with st.expander(f"**{po['id']}** — {PLATFORM_ICON.get(po['platform'],'')} {po['platform']} "
                         f"| 📦 {po['totalQty']} units | {fmt_inr(po['grandTotal'])} | {po['status']}"):
            c1, c2 = st.columns([4, 1])
            with c1:
                meta = [("RO Type",po.get("roType","—")),("Date",po["date"]),
                        ("Due",po["expectedDelivery"]),("Destination",po["destination"]),
                        ("SPOC",po.get("spocName","—")),("Buyer GST",po.get("buyerGST","—")),
                        ("Seller GST",po.get("sellerGST","—"))]
                mc = st.columns(4)
                for j,(lbl,val) in enumerate(meta):
                    if val and val != "—":
                        mc[j%4].markdown(f'<div style="background:#292524;border-radius:7px;padding:5px 9px;margin-bottom:6px;">'
                                         f'<div style="font-size:9px;color:#57534E;font-weight:700;">{lbl}</div>'
                                         f'<div style="font-size:11px;font-weight:600;color:#A8A29E;">{val}</div></div>',
                                         unsafe_allow_html=True)
            with c2:
                if po["status"] == "Pending":
                    if st.button("🚚 Create Shipments", key=f"cs_{po['id']}", type="primary"):
                        create_ships_from_po(po)
                        st.rerun()
            if po.get("items"):
                df = pd.DataFrame([{"Item Code":it["itemCode"],"SKU":it["sku"],"Product":it["name"][:35],
                                    "Qty":it["qty"],"MRP":fmt_inr(it["mrp"]),"Landing":fmt_inr(it["baseCost"]),
                                    "IGST":fmt_inr(round(it.get("igstAmt",0))),"Total":fmt_inr(it["total"])}
                                   for it in po["items"]])
                st.dataframe(df, use_container_width=True, hide_index=True)


def create_ships_from_po(po):
    user = st.session_state.user
    new_ships = []
    for it in po["items"]:
        prod = find_product(it.get("sku","") or it.get("itemCode",""))
        new_ships.append({
            "id":gen_id("SHP-"),"poId":po["id"],"platform":po["platform"],
            "sku":it.get("sku","") or it.get("itemCode",""),"itemCode":it.get("itemCode",""),
            "upc":it.get("upc",""),"product":it["name"],"qty":it["qty"],
            "status":"Pending","priority":"High","picker":"","packer":"","qcBy":"",
            "scannedBy":"","cartonId":"","createdOn":today(),
            "location":prod["location"] if prod else "","tracking":"",
            "mrp":it.get("mrp",0),"destination":po["destination"],"labelPrinted":False,
            "history":[{"a":f"Created from PO {po['id']}","by":user["name"],"t":get_ts()}]
        })
    st.session_state.ships = new_ships + st.session_state.ships
    st.session_state.pos = [{**p,"status":"In Progress"} if p["id"]==po["id"] else p
                            for p in st.session_state.pos]
    gs_save("ships")   # ← sync both
    gs_save("pos")
    st.success(f"🚚 {len(new_ships)} shipments created from {po['id']}")


# ══════════════════════════════════════════════════════════════════════════════
#  SHIPMENTS ADMIN
# ══════════════════════════════════════════════════════════════════════════════
def page_shipments():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 🚚 Shipments")
    c1, c2 = st.columns([3,1])
    with c1:
        st.markdown(f'<span style="color:#78716C;">{len(ss.ships)} shipments</span>',
                    unsafe_allow_html=True)
    with c2:
        if st.button("+ New Shipment", type="primary", use_container_width=True):
            ss.show_ship_form = not ss.show_ship_form

    if ss.show_ship_form:
        with st.form("new_ship_form"):
            c1,c2,c3 = st.columns(3)
            sku_opts = [f"{p['sku']} — {p['name'][:30]}" for p in ss.products]
            sku_sel  = c1.selectbox("Product SKU *", [""] + sku_opts)
            qty      = c2.number_input("Qty *", min_value=1, value=1)
            priority = c3.selectbox("Priority", ["Low","Medium","High","Urgent"], index=2)
            if st.form_submit_button("Create", type="primary"):
                if not sku_sel:
                    st.error("SKU required")
                else:
                    sku  = sku_sel.split(" — ")[0]
                    prod = find_product(sku)
                    ss.ships.insert(0, {
                        "id":gen_id("SHP-"),"sku":sku,"product":prod["name"] if prod else sku,
                        "qty":int(qty),"status":"Pending","priority":priority,
                        "picker":"","packer":"","qcBy":"","scannedBy":"","cartonId":"",
                        "poId":"","platform":"","itemCode":prod.get("itemCode","") if prod else "",
                        "upc":prod.get("upc","") if prod else "","createdOn":today(),
                        "location":prod.get("location","") if prod else "","tracking":"",
                        "mrp":prod["mrp"] if prod else 0,"destination":"","labelPrinted":False,
                        "history":[{"a":"Created","by":user["name"],"t":get_ts()}]
                    })
                    gs_save("ships")   # ← sync
                    ss.show_ship_form = False
                    st.success("🚚 Shipment created!")
                    st.rerun()

    sf1,sf2,sf3 = st.columns(3)
    flt_status   = sf1.selectbox("Filter Status",   ["All"] + SHIP_FLOW, key="shp_flt_s")
    flt_platform = sf2.selectbox("Filter Platform", ["All"] + PLATFORMS, key="shp_flt_p")
    flt_search   = sf3.text_input("Search",         key="shp_search")

    ships = ss.ships
    if flt_status   != "All": ships = [s for s in ships if s["status"] == flt_status]
    if flt_platform != "All": ships = [s for s in ships if s.get("platform") == flt_platform]
    if flt_search:
        q = flt_search.lower()
        ships = [s for s in ships if q in s["id"].lower() or q in s["sku"].lower()
                 or q in s["product"].lower()]

    for s in ships:
        sc_ = SC.get(s["status"],"#888")
        pc_ = PC.get(s["priority"],"#888")
        c1, c2 = st.columns([4,1])
        with c1:
            st.markdown(f"""<div class="fc">
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:3px;">
                    <span style="font-weight:700;font-size:13px;color:#FAFAF9;">{s["product"][:45]}</span>
                    <span style="font-size:10px;color:#D97706;">{s["id"]}</span>
                    {plat_badge(s.get("platform","")) if s.get("platform") else ""}
                    {status_badge(s["status"])}
                    <span class="tag" style="background:{pc_}22;color:{pc_};">{s["priority"]}</span>
                </div>
                <div style="font-size:11px;color:#78716C;">
                    SKU: {s["sku"]} &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9">{s["qty"]}</b>
                    {f' &nbsp;·&nbsp; 📍 {s["location"]}' if s.get("location") else ""}
                    {f' &nbsp;·&nbsp; PO: {s["poId"]}' if s.get("poId") else ""}
                </div>
            </div>""", unsafe_allow_html=True)
        with c2:
            if s["status"] != "Dispatched":
                new_s = st.selectbox("Update", ["—"]+[x for x in SHIP_FLOW if x != s["status"]],
                                     key=f"upd_{s['id']}", label_visibility="collapsed")
                if new_s and new_s != "—":
                    do_status(s["id"], new_s)   # gs_save("ships") is inside do_status
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PRODUCTS
# ══════════════════════════════════════════════════════════════════════════════
def page_products():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 🏪 Products")
    c1, c2 = st.columns(2)
    with c1:
        search = st.text_input("🔍 Search (SKU / Item Code / UPC / Name)", key="prod_search")
    with c2:
        bc_val = st.text_input("📷 Barcode / UPC Scan", key="prod_bc")
        if bc_val:
            found = find_product(bc_val)
            if found:
                real = found["available"] - found.get("reserved",0)
                st.success(f"✅ {found['name']} | Stock: **{real}** | {found.get('location','—')}")
            else:
                st.error(f"❌ Product not found: {bc_val}")

    hc1, _, hc3 = st.columns([3,2,1])
    hc1.markdown(f'<span style="color:#78716C;font-size:13px;">{len(ss.products)} products</span>',
                 unsafe_allow_html=True)
    if user["role"] == "Admin":
        if hc3.button("+ Add Product", type="primary"):
            ss.edit_product  = {}
            ss.show_prod_form = True

    filtered = ss.products
    if search:
        q = search.lower()
        filtered = [p for p in filtered if q in " ".join(
            [p["name"],p["sku"],p.get("itemCode",""),p.get("upc",""),p["category"]]).lower()]

    if ss.show_prod_form:
        ep = ss.edit_product or {}
        with st.form("prod_form"):
            st.markdown(f"**{'✏️ Edit' if ep.get('id') else '➕ New'} Product**")
            r1 = st.columns(3)
            sku       = r1[0].text_input("SKU *",        value=ep.get("sku",""))
            item_code = r1[1].text_input("Item Code",    value=ep.get("itemCode",""))
            upc       = r1[2].text_input("UPC",          value=ep.get("upc",""))
            r2 = st.columns([3,1])
            name      = r2[0].text_input("Name *",       value=ep.get("name",""))
            cat_idx   = CATEGORIES.index(ep["category"]) if ep.get("category") in CATEGORIES else 0
            category  = r2[1].selectbox("Category",      CATEGORIES, index=cat_idx)
            r3 = st.columns(4)
            hsn       = r3[0].text_input("HSN",          value=ep.get("hsn","85444299"))
            location  = r3[1].text_input("Location",     value=ep.get("location",""))
            supplier  = r3[2].text_input("Supplier",     value=ep.get("supplier","CPU TECH"))
            status_p  = r3[3].selectbox("Status",["Active","Inactive"],
                                        index=0 if ep.get("status","Active")=="Active" else 1)
            r4 = st.columns(3)
            mrp       = r4[0].number_input("MRP ₹",      value=float(ep.get("mrp",0)),  min_value=0.0)
            cost      = r4[1].number_input("Cost ₹",     value=float(ep.get("cost",0)), min_value=0.0, step=0.01)
            available = r4[2].number_input("Stock Qty",  value=int(ep.get("available",0)), min_value=0)
            qc_video   = st.text_input("🎥 QC Video URL",    value=ep.get("qcVideo",""))
            pack_video = st.text_input("📦 Packing Video URL",value=ep.get("packingVideo",""))
            notes_p    = st.text_input("Notes",          value=ep.get("notes",""))

            sb1, sb2 = st.columns([1,3])
            save = sb1.form_submit_button("Save", type="primary")
            canc = sb2.form_submit_button("Cancel")
            if canc:
                ss.show_prod_form = False; ss.edit_product = None; st.rerun()
            if save:
                if not sku or not name:
                    st.error("SKU and Name required")
                else:
                    pd_ = {"sku":sku,"itemCode":item_code,"upc":upc,"name":name,
                           "category":category,"hsn":hsn,"available":int(available),
                           "location":location,"supplier":supplier,"mrp":float(mrp),
                           "cost":float(cost),"qcVideo":qc_video,"packingVideo":pack_video,
                           "notes":notes_p,"status":status_p}
                    if ep.get("id"):
                        pd_["id"] = ep["id"]; pd_["reserved"] = ep.get("reserved",0)
                        ss.products = [pd_ if p["id"]==ep["id"] else p for p in ss.products]
                        st.success("✅ Product updated!")
                    else:
                        pd_["id"] = gen_id("P"); pd_["reserved"] = 0
                        ss.products.insert(0, pd_)
                        st.success("✅ Product added!")
                    gs_save("products")   # ← sync
                    ss.show_prod_form = False; ss.edit_product = None
                    st.rerun()

    if filtered:
        df_data = [{"Product":p["name"][:40],"Item Code":p.get("itemCode","—"),"SKU":p["sku"],
                    "Category":p["category"],"Stock":p["available"]-p.get("reserved",0),
                    "Location":p.get("location","—"),"MRP":fmt_inr(p["mrp"]),
                    "Status":"⚠️ LOW" if p["available"]-p.get("reserved",0)<50 else "✅ OK"}
                   for p in filtered]
        sel = st.dataframe(pd.DataFrame(df_data), use_container_width=True, hide_index=True,
                           on_select="rerun", selection_mode="single-row")
        if user["role"]=="Admin" and sel and sel.selection.rows:
            idx = sel.selection.rows[0]
            if st.button(f"✏️ Edit: {filtered[idx]['name'][:30]}"):
                ss.edit_product = filtered[idx]; ss.show_prod_form = True; st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PICK VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_pick():
    ships = st.session_state.ships
    mine  = [s for s in ships if s["status"] in ("Pending","Picking")]

    st.markdown("### 🧺 Pick List")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("⏳ To Pick",    len([s for s in ships if s["status"]=="Pending"]))
    c2.metric("🔵 Picking",   len([s for s in ships if s["status"]=="Picking"]))
    c3.metric("✅ Picked",    len([s for s in ships if s["status"]=="Picked"]))
    c4.metric("📦 Total Units",sum(s["qty"] for s in mine))

    if not mine:
        st.success("✅ Sab pick ho gaya! 🎉"); return

    for s in mine:
        sc_ = SC.get(s["status"],"#888")
        pc_ = PC.get(s["priority"],"#888")
        prod = find_product(s.get("itemCode","") or s["sku"])
        c1, c2 = st.columns([4,1])
        with c1:
            vid = (f'<a href="{prod["qcVideo"]}" target="_blank" style="color:#F59E0B;font-size:11px;'
                   f'text-decoration:none;">🎥 QC Video</a>') if prod and prod.get("qcVideo") else ""
            st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                <div style="font-weight:800;font-size:14px;color:#FAFAF9;margin-bottom:5px;">{s["product"]}</div>
                <div style="font-size:12px;color:#78716C;flex-wrap:wrap;margin-bottom:6px;">
                    📋 {s["id"]}
                    {f' &nbsp;·&nbsp; Item: <b style="color:#F59E0B">{s["itemCode"]}</b>' if s.get("itemCode") else ""}
                    &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9;font-size:18px;">{s["qty"]}</b>
                    &nbsp;·&nbsp; 📍 <b style="color:#D97706;font-size:15px;">{s.get("location") or (prod["location"] if prod else "Check master")}</b>
                </div>
                {status_badge(s["status"])}
                <span class="tag" style="background:{pc_}22;color:{pc_};margin-left:5px;">{s["priority"]}</span>
                {plat_badge(s.get("platform","")) if s.get("platform") else ""}
                {f'<div style="margin-top:6px;">{vid}</div>' if vid else ""}
            </div>""", unsafe_allow_html=True)
        with c2:
            if s["status"] == "Pending":
                if st.button("🧺 Start",  key=f"ps_{s['id']}", use_container_width=True, type="primary"):
                    do_status(s["id"], "Picking"); st.rerun()
            elif s["status"] == "Picking":
                if st.button("✅ Picked!", key=f"pd_{s['id']}", use_container_width=True, type="primary"):
                    do_status(s["id"], "Picked"); st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  LABEL PRINTER
# ══════════════════════════════════════════════════════════════════════════════
def page_label_printer():
    ships  = st.session_state.ships
    search = st.text_input("🔍 Search", key="lbl_search")
    filtered = [s for s in ships if not search or search.lower() in
                " ".join([s["id"],s["sku"],s["product"]]).lower()]
    for s in filtered:
        c1, c2 = st.columns([4,1])
        with c1:
            st.markdown(f"""<div class="fc">
                <div style="font-weight:700;font-size:13px;color:#FAFAF9;">{s["product"]}</div>
                <div style="font-size:11px;color:#78716C;">{s["id"]} · Qty: {s["qty"]}
                    {f' · Item: {s["itemCode"]}' if s.get("itemCode") else ""}
                    {f' · UPC: {s["upc"]}' if s.get("upc") else ""}
                    {f' · 📍 {s["location"]}' if s.get("location") else ""}
                </div>
            </div>""", unsafe_allow_html=True)
        with c2:
            html = f"""<html><body style="font-family:sans-serif;padding:20px;max-width:340px;">
            <h2>{s["id"]}</h2><p><b>{s["product"]}</b><br>SKU: {s["sku"]}
            {f'<br>Item: {s["itemCode"]}' if s.get("itemCode") else ""}
            {f'<br>UPC: {s["upc"]}' if s.get("upc") else ""}
            <br>Qty: {s["qty"]} · MRP: ₹{s["mrp"]} · Loc: {s.get("location","—")}
            {f'<br>PO: {s["poId"]}' if s.get("poId") else ""}
            </p><p style="font-size:9px;text-align:center;">Feory WMS · FEDUS · {s["id"]}</p>
            </body></html>"""
            st.download_button("🏷️ Label", data=html.encode(),
                               file_name=f"label_{s['id']}.html", mime="text/html",
                               key=f"lbl_{s['id']}", use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  QC VIEW
# ══════════════════════════════════════════════════════════════════════════════
QC_CHECKLIST = [
    "✅ Product sahi hai — SKU / Item Code / UPC match karo",
    "✅ MRP sahi hai — packaging pe check karo",
    "✅ Product damage nahi hai",
    "✅ Barcode/UPC label sahi hai",
    "✅ Quantity sahi hai",
    "✅ Manufacturing / Expiry date check karo (if applicable)",
]

def page_qc():
    ships  = st.session_state.ships
    to_qc  = [s for s in ships if s["status"] == "Picked"]
    in_qc  = [s for s in ships if s["status"] == "QC"]
    passed = [s for s in ships if s["status"] == "QC Passed"]

    st.markdown("### 🔍 QC Check")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📬 Picked",       len(to_qc))
    c2.metric("🔍 In Progress",  len(in_qc))
    c3.metric("✅ QC Passed",    len(passed))
    c4.metric("📦 In Packing",   len([s for s in ships if s["status"] in ("Packing","Packed")]))

    def qc_card(s, lbl, target, color):
        prod = find_product(s.get("itemCode","") or s["sku"])
        sc_  = SC.get(s["status"],"#888")
        cl   = "".join(f'<div style="font-size:12px;color:#A8A29E;padding:2px 0;">{c}</div>' for c in QC_CHECKLIST)
        vid  = (f'<a href="{prod["qcVideo"]}" target="_blank" style="color:#FDE68A;font-size:12px;'
                f'text-decoration:none;display:block;margin-top:6px;">🎥 QC Video</a>') \
               if prod and prod.get("qcVideo") else \
               '<div style="font-size:11px;color:#57534E;margin-top:4px;">ℹ️ QC video nahi hai</div>'
        c1, c2 = st.columns([4,1])
        with c1:
            st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                <div style="font-weight:800;font-size:14px;color:#FAFAF9;">{s["product"]}</div>
                <div style="font-size:12px;color:#78716C;margin:5px 0 8px;">
                    📋 {s["id"]} &nbsp;·&nbsp; SKU: {s["sku"]}
                    &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9;font-size:16px;">{s["qty"]}</b>
                </div>
                <div style="background:#292524;border-radius:8px;padding:10px 12px;margin-bottom:8px;">
                    <div style="font-size:10px;font-weight:700;color:#F59E0B;letter-spacing:1px;margin-bottom:7px;">🔍 QC CHECKLIST</div>
                    {cl}
                </div>{vid}
            </div>""", unsafe_allow_html=True)
        with c2:
            if st.button(lbl, key=f"qc_{s['id']}", use_container_width=True, type="primary"):
                do_status(s["id"], target); st.rerun()

    if not to_qc and not in_qc:
        st.success("✅ Koi pending QC nahi!")
    if to_qc:
        st.markdown('<div class="section-label">📬 Picked — QC Shuru Karo</div>', unsafe_allow_html=True)
        for s in to_qc:  qc_card(s,"🔍 Start QC","QC","#F59E0B")
    if in_qc:
        st.markdown('<div class="section-label">🔍 In Progress</div>', unsafe_allow_html=True)
        for s in in_qc:  qc_card(s,"✅ QC Pass","QC Passed","#84CC16")
    if passed:
        st.markdown('<div class="section-label">✅ QC Passed</div>', unsafe_allow_html=True)
        for s in passed:
            st.markdown(f"""<div class="fc" style="opacity:.75;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:600;color:#FAFAF9;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · QC by {s.get("qcBy","—")}</div>
                    </div>{status_badge("QC Passed")}
                </div>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PACKING VIEW
# ══════════════════════════════════════════════════════════════════════════════
PACK_CHECKLIST = [
    "📦 Sahi size box use karo","🔒 Seal properly karo","🏷️ UPC barcode label bahar chipkao",
    "📋 MRP label visible hona chahiye","⚠️ Fragile items ko bubble wrap karo","✅ Final count check karo",
]

def page_pack():
    ships   = st.session_state.ships
    to_pack = [s for s in ships if s["status"] == "QC Passed"]
    packing = [s for s in ships if s["status"] == "Packing"]
    packed  = [s for s in ships if s["status"] == "Packed"]

    st.markdown("### 📦 Packing")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("✅ QC Passed",  len(to_pack))
    c2.metric("📦 Packing",   len(packing))
    c3.metric("✅ Packed",    len(packed))
    c4.metric("📷 Scanned",   len([s for s in ships if s["status"]=="Scanned"]))

    def pack_card(s, lbl, target):
        prod = find_product(s.get("itemCode","") or s["sku"])
        sc_  = SC.get(s["status"],"#888")
        cl   = "".join(f'<div style="font-size:12px;color:#A8A29E;padding:2px 0;">{c}</div>' for c in PACK_CHECKLIST)
        vid  = (f'<a href="{prod["packingVideo"]}" target="_blank" style="color:#86EFAC;font-size:12px;'
                f'text-decoration:none;display:block;margin-top:6px;">🎥 Packing Video</a>') \
               if prod and prod.get("packingVideo") else \
               '<div style="font-size:11px;color:#57534E;margin-top:4px;">ℹ️ Packing video nahi hai</div>'
        notes_html = (f'<div style="font-size:11px;color:#FDE68A;margin-top:6px;background:#F59E0B11;'
                      f'padding:5px 9px;border-radius:7px;">⚠️ {prod["notes"]}</div>') \
                     if prod and prod.get("notes") else ""
        c1, c2 = st.columns([4,1])
        with c1:
            st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                <div style="font-weight:800;font-size:14px;color:#FAFAF9;">{s["product"]}</div>
                <div style="font-size:12px;color:#78716C;margin:5px 0 8px;">
                    📋 {s["id"]} &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9;font-size:16px;">{s["qty"]}</b>
                    {f' &nbsp;·&nbsp; QC: <b style="color:#84CC16">{s["qcBy"]}</b>' if s.get("qcBy") else ""}
                </div>
                <div style="background:#292524;border-radius:8px;padding:10px 12px;margin-bottom:8px;">
                    <div style="font-size:10px;font-weight:700;color:#16A34A;letter-spacing:1px;margin-bottom:7px;">📦 PACKING CHECKLIST</div>
                    {cl}
                </div>{vid}{notes_html}
            </div>""", unsafe_allow_html=True)
        with c2:
            if st.button(lbl, key=f"pk_{s['id']}", use_container_width=True, type="primary"):
                do_status(s["id"], target); st.rerun()

    if not to_pack and not packing:
        st.success("✅ Koi pending packing nahi!")
    if to_pack:
        st.markdown('<div class="section-label">✅ QC Passed — Packing Shuru Karo</div>', unsafe_allow_html=True)
        for s in to_pack: pack_card(s,"📦 Start Packing","Packing")
    if packing:
        st.markdown('<div class="section-label">📦 Packing In Progress</div>', unsafe_allow_html=True)
        for s in packing: pack_card(s,"✅ Packed!","Packed")
    if packed:
        st.markdown('<div class="section-label">✅ Packed — Scanning Ready</div>', unsafe_allow_html=True)
        for s in packed:
            st.markdown(f"""<div class="fc" style="opacity:.75;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:600;color:#FAFAF9;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · Packed by {s.get("packer","—")}</div>
                    </div>{status_badge("Packed")}
                </div>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  BARCODE SCAN
# ══════════════════════════════════════════════════════════════════════════════
def page_bscan():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 📷 Barcode Scan")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📦 Packed",    len([s for s in ss.ships if s["status"]=="Packed"]))
    c2.metric("📷 Scanned",   len([s for s in ss.ships if s["status"]=="Scanned"]))
    c3.metric("🚀 Dispatched",len([s for s in ss.ships if s["status"]=="Dispatched"]))
    po_ids = list({s["poId"] for s in ss.ships if s.get("poId")})
    c4.metric("📋 Active POs",len(po_ids))

    sel_po  = st.selectbox("Filter by PO", ["ALL"] + po_ids, key="scan_po_filter")
    packed  = [s for s in ss.ships if s["status"]=="Packed"  and (sel_po=="ALL" or s.get("poId")==sel_po)]
    scanned = [s for s in ss.ships if s["status"]=="Scanned" and (sel_po=="ALL" or s.get("poId")==sel_po)]

    scan_col, log_col = st.columns([3,2])

    with scan_col:
        with st.form("scan_form", clear_on_submit=True):
            scan_val = st.text_input("Scan / type SHP-ID, SKU, Item Code, or UPC",
                                     placeholder="SHP-XXXXX ya barcode...")
            if st.form_submit_button("SCAN ➜", use_container_width=True, type="primary"):
                v = scan_val.strip().upper()
                if v:
                    ship = next((s for s in ss.ships
                                 if s["status"]=="Packed"
                                 and (sel_po=="ALL" or s.get("poId")==sel_po)
                                 and v in (s["id"], s["sku"], s.get("itemCode",""), s.get("upc",""))), None)
                    if ship:
                        do_status(ship["id"], "Scanned", {"scannedBy": user["name"]})
                        # gs_save("ships") already called inside do_status
                        ss.scan_log.insert(0, {"ok":True,"id":v,
                                               "msg":f"✅ {ship['product'][:30]} · Qty {ship['qty']}",
                                               "t":get_ts()})
                        st.success(f"✅ Scanned: {ship['id']}")
                    else:
                        already = next((s for s in ss.ships if s["status"]=="Scanned"
                                        and v in (s["id"], s["sku"], s.get("itemCode",""))), None)
                        msg = f"⚠️ Already scanned — {already['id']}" if already else "❌ Not found or not packed"
                        ss.scan_log.insert(0, {"ok":False,"id":v,"msg":msg,"t":get_ts()})
                        st.error(msg)
                    st.rerun()

        if packed:
            st.markdown('<div class="section-label">📦 Packed — Scan Pending</div>', unsafe_allow_html=True)
            for s in packed:
                st.markdown(f"""<div class="fc">
                    <div style="font-size:12px;font-weight:600;color:#E7E5E4;">{s["product"][:40]}</div>
                    <div style="font-size:10px;color:#78716C;">{s["id"]} · {s["qty"]} units
                        {f' · UPC: {s["upc"]}' if s.get("upc") else ""}
                    </div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("📷 Koi packed item nahi")

    with log_col:
        st.markdown('<div class="section-label">📋 Scan Log</div>', unsafe_allow_html=True)
        if not ss.scan_log:
            st.markdown('<span style="color:#57534E;font-size:12px;">Koi scan nahi hua abhi</span>',
                        unsafe_allow_html=True)
        for entry in ss.scan_log[:30]:
            color = "#86EFAC" if entry["ok"] else "#FCA5A5"
            st.markdown(f"""<div style="padding:6px 0;border-bottom:1px solid #292524;">
                <div style="font-size:11px;font-weight:600;color:{color};">{entry["msg"]}</div>
                <div style="font-size:10px;color:#57534E;">{entry["id"]} · {entry["t"]}</div>
            </div>""", unsafe_allow_html=True)
        if scanned:
            st.markdown('<div class="section-label">✅ Scanned</div>', unsafe_allow_html=True)
            for s in scanned:
                st.markdown(f"""<div style="padding:6px 0;border-bottom:1px solid #292524;">
                    <div style="font-size:11px;font-weight:600;color:#E7E5E4;">{s["product"][:35]}</div>
                    <div style="font-size:10px;color:#78716C;">{s["id"]} · {s["qty"]} units</div>
                </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  MASTER CARTON
# ══════════════════════════════════════════════════════════════════════════════
def page_carton():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 📦 Master Carton")
    c1,c2,c3,c4 = st.columns(4)
    scanned_free = [s for s in ss.ships if s["status"]=="Scanned" and not s.get("cartonId")]
    c1.metric("📷 Scanned Free", len(scanned_free))
    c2.metric("📦 Open",         len([c for c in ss.cartons if not c.get("sealed")]))
    c3.metric("🔒 Sealed",       len([c for c in ss.cartons if c.get("sealed")]))
    c4.metric("📊 Total Units",   sum(c.get("totalQty",0) for c in ss.cartons))

    po_ids  = list({s["poId"] for s in ss.ships if s.get("poId")})
    sel_po  = st.selectbox("Filter by PO", ["ALL"] + po_ids, key="ctn_po")
    scanned = [s for s in ss.ships if s["status"]=="Scanned" and not s.get("cartonId")
               and (sel_po=="ALL" or s.get("poId")==sel_po)]

    active_id = ss.active_carton
    active_c  = next((c for c in ss.cartons if c["id"]==active_id), None) if active_id else None

    if active_c:
        tags = " ".join(f'<span class="tag" style="background:#16A34A22;color:#86EFAC;">{sid}</span>'
                        for sid in active_c["shipIds"])
        st.markdown(f"""<div style="background:#F59E0B18;border:2px solid #F59E0B55;border-radius:12px;padding:14px 18px;margin-bottom:14px;">
            <div style="font-size:10px;color:#F59E0B;font-weight:700;">ACTIVE CARTON</div>
            <div style="font-size:22px;font-weight:900;color:#FDE68A;">{active_c["id"]}</div>
            <div style="font-size:12px;color:#78716C;">📍 {active_c["destination"]} · {len(active_c["shipIds"])} items · {active_c["totalQty"]} units</div>
            <div style="margin-top:8px;">{tags}</div>
        </div>""", unsafe_allow_html=True)
        bc1, bc2 = st.columns(2)
        if bc1.button("🔒 Seal Carton", type="primary"):
            if not active_c["shipIds"]:
                st.error("Carton mein kuch add karo pehle")
            else:
                ss.cartons = [{**c,"sealed":True,"status":"Sealed"} if c["id"]==active_id else c
                              for c in ss.cartons]
                ss.active_carton = None
                gs_save("cartons")   # ← sync
                st.success(f"🔒 Carton sealed: {active_id}"); st.rerun()
        if bc2.button("✕ Close"):
            ss.active_carton = None; st.rerun()
    else:
        with st.expander("+ Open New Carton"):
            with st.form("open_carton"):
                cc1,cc2,cc3 = st.columns(3)
                dest    = cc1.text_input("Destination *")
                weight  = cc2.text_input("Weight", placeholder="15kg")
                po_link = cc3.selectbox("Link PO", ["All / No PO"] + po_ids)
                notes   = st.text_input("Notes")
                if st.form_submit_button("✅ Open Carton", type="primary"):
                    if not dest:
                        st.error("Destination required")
                    else:
                        nc = {"id":"CTN-"+gen_id(""),"shipIds":[],"totalQty":0,"totalSKUs":0,
                              "status":"Open","createdBy":user["name"],"createdOn":today(),
                              "destination":dest,"weight":weight,"notes":notes,
                              "poId":po_link,"sealed":False}
                        ss.cartons.insert(0, nc)
                        ss.active_carton = nc["id"]
                        gs_save("cartons")   # ← sync
                        st.success(f"📦 Carton opened: {nc['id']}"); st.rerun()

    if scanned:
        st.markdown('<div class="section-label">📷 Scanned — Add to Carton</div>', unsafe_allow_html=True)
        for s in scanned:
            c1, c2 = st.columns([4,1])
            with c1:
                st.markdown(f"""<div class="fc">
                    <div style="font-size:12px;font-weight:600;color:#E7E5E4;">{s["product"][:40]}</div>
                    <div style="font-size:10px;color:#78716C;">{s["id"]} · {s["qty"]} units{f' · PO: {s["poId"]}' if s.get("poId") else ""}</div>
                </div>""", unsafe_allow_html=True)
            with c2:
                if st.button("+ Add", key=f"ac_{s['id']}", disabled=not active_c, use_container_width=True):
                    if s["id"] not in active_c["shipIds"]:
                        ss.cartons = [{**c,
                                       "shipIds": c["shipIds"]+[s["id"]],
                                       "totalQty": c["totalQty"]+s["qty"],
                                       "totalSKUs": c["totalSKUs"]+1}
                                      if c["id"]==active_id else c for c in ss.cartons]
                        ss.ships   = [{**sh,"cartonId":active_id} if sh["id"]==s["id"] else sh
                                      for sh in ss.ships]
                        gs_save("cartons")   # ← sync both
                        gs_save("ships")
                        st.success(f"✅ {s['id']} → {active_id}"); st.rerun()

    if ss.cartons:
        st.markdown('<div class="section-label">📦 All Cartons</div>', unsafe_allow_html=True)
        for c in ss.cartons:
            bc = "#9333EA" if c.get("sealed") else "#F59E0B"
            tags = " ".join(f'<span style="font-size:10px;background:#292524;padding:2px 8px;border-radius:20px;color:#A8A29E;">{sid}</span>'
                            for sid in c.get("shipIds",[]))
            c1, c2 = st.columns([4,1])
            with c1:
                st.markdown(f"""<div class="fc" style="border-left:3px solid {bc};">
                    <div style="display:flex;gap:8px;align-items:center;margin-bottom:4px;">
                        <span style="font-weight:900;font-size:15px;color:#FDE68A;">{c["id"]}</span>
                        {status_badge("Sealed") if c.get("sealed") else '<span class="tag" style="background:#FFFBEB;color:#92400E;">🟡 Open</span>'}
                    </div>
                    <div style="font-size:11px;color:#78716C;">📍 {c["destination"]} · {len(c["shipIds"])} ships · {c["totalQty"]} units{f' · {c["weight"]}' if c.get("weight") else ""} · {c["createdBy"]} · {c["createdOn"]}</div>
                    <div style="margin-top:8px;">{tags}</div>
                </div>""", unsafe_allow_html=True)
            with c2:
                if not c.get("sealed") and ss.active_carton != c["id"]:
                    if st.button("Resume", key=f"res_{c['id']}", use_container_width=True):
                        ss.active_carton = c["id"]; st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  DISPATCH
# ══════════════════════════════════════════════════════════════════════════════
def page_dispatch():
    ships   = st.session_state.ships
    cartons = st.session_state.cartons
    ready   = [s for s in ships if s["status"] in ("Scanned","Packed")]

    st.markdown("### 🚀 Dispatch")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📷 Scanned",    len([s for s in ships if s["status"]=="Scanned"]))
    c2.metric("📦 Packed",     len([s for s in ships if s["status"]=="Packed"]))
    c3.metric("🚀 Dispatched", len([s for s in ships if s["status"]=="Dispatched"]))
    c4.metric("🔒 Sealed Cartons", len([c for c in cartons if c.get("sealed")]))

    if not ready:
        st.success("🚀 Koi ready shipment nahi!")
    else:
        for s in ready:
            sc_ = SC.get(s["status"],"#888")
            c1, c2 = st.columns([4,1])
            with c1:
                st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                    <div style="font-weight:700;font-size:13px;color:#FAFAF9;">{s["product"]}</div>
                    <div style="font-size:11px;color:#78716C;">
                        {s["id"]} · Qty: <b style="color:#FAFAF9">{s["qty"]}</b>
                        {f' · 📍 {s["destination"]}' if s.get("destination") else ""}
                        {f' · 📦 <b style="color:#F59E0B">{s["cartonId"]}</b>' if s.get("cartonId") else ""}
                        {f' · PO: {s["poId"]}' if s.get("poId") else ""}
                    </div>
                </div>""", unsafe_allow_html=True)
            with c2:
                if st.button("🚀 Dispatch", key=f"dsp_{s['id']}", use_container_width=True, type="primary"):
                    do_status(s["id"], "Dispatched"); st.rerun()

    dispatched = [s for s in ships if s["status"]=="Dispatched"]
    if dispatched:
        st.markdown('<div class="section-label">✅ Dispatched</div>', unsafe_allow_html=True)
        for s in dispatched:
            st.markdown(f"""<div class="fc" style="opacity:.7;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:600;color:#FAFAF9;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · {s.get("tracking","—")}</div>
                    </div>{status_badge("Dispatched")}
                </div>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  GRN
# ══════════════════════════════════════════════════════════════════════════════
def page_grn():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 📬 GRN / Inbound")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📋 Total GRNs",  len(ss.grns))
    c2.metric("✅ Received",    len([g for g in ss.grns if g["status"]=="Received"]))
    c3.metric("🔄 Partial",     len([g for g in ss.grns if g["status"]=="Partially Received"]))
    c4.metric("🏪 Total SKUs",  len(ss.products))

    tab1, tab2 = st.tabs(["📋 GRN History", "+ New GRN"])

    with tab2:
        with st.form("new_grn"):
            st.markdown("**📬 New GRN**")
            r1 = st.columns(4)
            supplier   = r1[0].text_input("Supplier *")
            invoice_no = r1[1].text_input("Invoice No *")
            platform   = r1[2].selectbox("Platform", PLATFORMS)
            grn_date   = r1[3].text_input("Date", value=today())
            notes      = st.text_input("Notes")

            st.markdown("**Items** *(leave blank rows empty)*")
            items_data = []
            for i in range(5):
                cols = st.columns([1.5,2,1,1,1,1])
                sku_g  = cols[0].text_input("SKU",       key=f"gs_{i}")
                name_g = cols[1].text_input("Product",   key=f"gn_{i}")
                exp_g  = cols[2].number_input("Expected",key=f"ge_{i}", min_value=0, value=0)
                rec_g  = cols[3].number_input("Received",key=f"gr_{i}", min_value=0, value=0)
                dmg_g  = cols[4].number_input("Damaged", key=f"gd_{i}", min_value=0, value=0)
                cond_g = cols[5].selectbox("Cond",       COND_OPTS, key=f"gc_{i}")
                if sku_g or name_g:
                    items_data.append({"sku":sku_g,"name":name_g,"expectedQty":int(exp_g),
                                       "receivedQty":int(rec_g),"damaged":int(dmg_g),"condition":cond_g})

            if st.form_submit_button("✅ Submit GRN & Update Stock", type="primary"):
                if not invoice_no or not supplier:
                    st.error("Invoice No aur Supplier required")
                else:
                    items_f = [it for it in items_data if it["receivedQty"] > 0]
                    grn = {"id":gen_id("GRN-"),"supplier":supplier,"invoiceNo":invoice_no,
                           "platform":platform,"date":grn_date,"notes":notes,
                           "items":items_f,"receivedBy":user["name"],
                           "status":"Received" if all(it["receivedQty"]>=it["expectedQty"] for it in items_f) else "Partially Received"}
                    ss.grns.insert(0, grn)
                    for it in items_f:
                        net = it["receivedQty"] - it.get("damaged",0)
                        if net > 0:
                            ss.products = [{**p,"available":p["available"]+net}
                                           if (p["sku"]==it["sku"] or p.get("itemCode")==it["sku"]) else p
                                           for p in ss.products]
                    gs_save("grns")       # ← sync both
                    gs_save("products")
                    st.success(f"✅ GRN {grn['id']} created! Inventory updated."); st.rerun()

    with tab1:
        if not ss.grns:
            st.info("📋 Abhi koi GRN nahi")
        for g in ss.grns:
            with st.expander(f"**{g['id']}** — {g['supplier']} · {g['invoiceNo']} · {g['status']}"):
                mc = st.columns(4)
                for j,(l,v) in enumerate([("Supplier",g["supplier"]),("Invoice",g["invoiceNo"]),
                                          ("Date",g["date"]),("Received By",g["receivedBy"])]):
                    mc[j].markdown(f'<div style="background:#292524;border-radius:7px;padding:5px 9px;">'
                                   f'<div style="font-size:9px;color:#57534E;font-weight:700;">{l.upper()}</div>'
                                   f'<div style="font-size:11px;font-weight:600;color:#A8A29E;">{v}</div></div>',
                                   unsafe_allow_html=True)
                st.markdown("")
                df = pd.DataFrame([{"SKU":it["sku"],"Product":it.get("name","")[:30],
                                    "Expected":it["expectedQty"],"Received":it["receivedQty"],
                                    "Damaged":it.get("damaged",0),"Condition":it["condition"],
                                    "Added":max(0,it["receivedQty"]-it.get("damaged",0))}
                                   for it in g["items"]])
                st.dataframe(df, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
#  STOCK VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_stock():
    products = st.session_state.products
    st.markdown("### 🛒 Stock View")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("🏪 Total SKUs",  len(products))
    c2.metric("📦 Total Stock", sum(p["available"] for p in products))
    c3.metric("⚠️ Low Stock",   len([p for p in products if p["available"]-p.get("reserved",0)<50]))
    avg = sum(p["mrp"] for p in products)/len(products) if products else 0
    c4.metric("💰 Avg MRP",     fmt_inr(avg))

    df = pd.DataFrame([{"Product":p["name"][:40],"SKU":p["sku"],
                        "Item Code":p.get("itemCode","—"),"Category":p["category"],
                        "Available":p["available"],"Reserved":p.get("reserved",0),
                        "Free Stock":p["available"]-p.get("reserved",0),
                        "Location":p.get("location","—"),"MRP":fmt_inr(p["mrp"]),
                        "Status":"⚠️ LOW" if p["available"]-p.get("reserved",0)<50 else "✅ OK"}
                       for p in products])
    st.dataframe(df, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
#  INBOUND POs (Receiver)
# ══════════════════════════════════════════════════════════════════════════════
def page_inbound_pos():
    st.markdown("### 📋 Pending POs (Inbound)")
    open_pos = [p for p in st.session_state.pos if p["status"] != "Completed"]
    if not open_pos:
        st.success("✅ Saare POs process ho gaye!"); return
    for po in open_pos:
        pc = PLATFORM_COLOR.get(po["platform"],"#888")
        with st.expander(f"**{po['id']}** — {PLATFORM_ICON.get(po['platform'],'')} {po['platform']} "
                         f"· {po['totalQty']} units · {fmt_inr(po['grandTotal'])} · Due {po['expectedDelivery']}"):
            for it in po["items"]:
                st.markdown(f'<span style="font-size:11px;color:#A8A29E;">• {it["name"]} × '
                            f'<b style="color:#FAFAF9">{it["qty"]}</b></span>', unsafe_allow_html=True)
            if st.button("📋 Create GRN", key=f"grn_{po['id']}", type="primary"):
                st.session_state.page = "grn"; st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  EMPLOYEES
# ══════════════════════════════════════════════════════════════════════════════
def page_employees():
    ss = st.session_state
    st.markdown("### 👥 Employees")
    st.markdown(f'<span style="color:#78716C;">{len(ss.employees)} employees</span>',
                unsafe_allow_html=True)

    with st.expander("+ Add Employee"):
        with st.form("add_emp"):
            r1 = st.columns(3)
            name     = r1[0].text_input("Full Name *")
            username = r1[1].text_input("Username *")
            password = r1[2].text_input("Password *", type="password")
            r2 = st.columns(3)
            role   = r2[0].selectbox("Role",  [r for r in ROLES if r != "Admin"])
            phone  = r2[1].text_input("Phone")
            shift  = r2[2].selectbox("Shift", ["Morning","Evening","Night"])
            r3 = st.columns(3)
            salary = r3[0].text_input("Salary ₹")
            joined = r3[1].text_input("Joining Date", placeholder="2026-01-01")
            status = r3[2].selectbox("Status", ["Active","Inactive","On Leave"])
            if st.form_submit_button("Add Employee", type="primary"):
                if not name or not username:
                    st.error("Name aur Username required")
                else:
                    avatar = "".join(p[0].upper() for p in name.split()[:2])
                    ss.employees.append({
                        "id":len(ss.employees)+1000,"name":name,"username":username,
                        "password":password,"role":role,"avatar":avatar,
                        "phone":phone,"salary":salary,"shift":shift,"joined":joined,"status":status
                    })
                    gs_save("employees")   # ← sync
                    st.success(f"✅ {name} added!"); st.rerun()

    for e in ss.employees:
        rc  = ROLE_COLOR.get(e["role"],"#888")
        sc_ = "#DCFCE7" if e.get("status","Active")=="Active" else "#FEE2E2"
        st.markdown(f"""<div class="fc">
            <div style="display:flex;align-items:center;gap:12px;">
                <div style="width:32px;height:32px;border-radius:50%;background:{rc}22;border:1.5px solid {rc};
                    display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;
                    color:{rc};flex-shrink:0;">{e["avatar"]}</div>
                <div style="flex:1;">
                    <div style="font-weight:700;font-size:13px;color:#FAFAF9;">{e["name"]}</div>
                    <div style="font-size:10px;color:#57534E;">{e["username"]}</div>
                </div>
                <span class="tag" style="background:{rc}18;color:{rc};">{e["role"]}</span>
                <span style="font-size:11px;color:#A8A29E;">{e.get("shift","Morning")}</span>
                <span style="font-size:11px;color:#A8A29E;">{e.get("phone","—")}</span>
                <span class="tag" style="background:{sc_};color:{'#14532D' if e.get('status','Active')=='Active' else '#991B1B'};">{e.get("status","Active")}</span>
            </div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN ROUTER
# ══════════════════════════════════════════════════════════════════════════════
def main():
    if not st.session_state.user:
        page_login()
        return

    render_sidebar()

    page = st.session_state.page
    if   page == "dashboard": page_dashboard()
    elif page == "pos":        page_po_manager()
    elif page == "shipments":  page_shipments()
    elif page == "grn":        page_grn()
    elif page == "products":   page_products()
    elif page == "employees":  page_employees()
    elif page == "pick":       page_pick()
    elif page == "plabel":     page_label_printer()
    elif page == "pack":       page_pack()
    elif page == "qc":         page_qc()
    elif page == "bscan":      page_bscan()
    elif page == "carton":     page_carton()
    elif page == "dispatch":   page_dispatch()
    elif page == "stock":      page_stock()
    elif page == "inpos":      page_inbound_pos()
    else:
        st.error(f"Unknown page: {page}")

main()
