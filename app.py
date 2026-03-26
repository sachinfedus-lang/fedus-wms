# app.py — Feory WMS: FEDUS Warehouse Management System
# Single-file Streamlit app  |  streamlit run app.py
# Deploy: push to GitHub → connect Streamlit Community Cloud

import streamlit as st
import pandas as pd
from datetime import date, datetime
import random
import string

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
/* Inputs */
.stTextInput input,.stNumberInput input,.stDateInput input { background:#292524 !important; border:1.5px solid #3C3836 !important; color:#FAFAF9 !important; border-radius:8px !important; }
.stSelectbox > div > div { background:#292524 !important; border:1.5px solid #3C3836 !important; color:#FAFAF9 !important; border-radius:8px !important; }
.stTextArea textarea { background:#292524 !important; border:1.5px solid #3C3836 !important; color:#FAFAF9 !important; border-radius:8px !important; }
/* Metrics */
[data-testid="metric-container"] { background:#1C1917 !important; border:1px solid #292524; border-radius:12px; padding:14px 16px; }
[data-testid="stMetricLabel"] p { color:#78716C !important; font-size:11px !important; font-weight:700 !important; letter-spacing:0.5px; }
[data-testid="stMetricValue"] { color:#FAFAF9 !important; }
/* Expanders */
.streamlit-expanderHeader { background:#1C1917 !important; border:1px solid #292524 !important; color:#FAFAF9 !important; border-radius:8px; }
.streamlit-expanderContent { background:#1C1917 !important; border:1px solid #292524 !important; }
/* DataFrame */
.stDataFrame { background:#1C1917 !important; }
/* Forms */
[data-testid="stForm"] { background:#1C1917; border:1px solid #292524; border-radius:12px; padding:16px; }
/* Buttons */
.stButton > button { border-radius:8px; font-weight:700; font-family:'Outfit',sans-serif; }
/* Tabs */
[data-testid="stTabs"] button { color:#78716C !important; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#FAFAF9 !important; border-bottom-color:#E11D48 !important; }
/* Checkbox */
.stCheckbox label p { color:#A8A29E !important; }
/* Radio */
.stRadio label p { color:#A8A29E !important; }
/* Divider */
[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlock"] { gap:0; }
/* Generic card */
.fc { background:#1C1917; border:1px solid #292524; border-radius:12px; padding:14px 16px; margin-bottom:10px; }
.tag { display:inline-block; padding:2px 10px; border-radius:20px; font-size:11px; font-weight:700; white-space:nowrap; }
.kpi-num { font-size:26px; font-weight:900; line-height:1; margin:4px 0 2px; }
.section-label { font-size:13px; font-weight:800; color:#E7E5E4; border-left:3px solid #E11D48; padding-left:8px; margin:14px 0 10px; }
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
        if code and (p["sku"] == code or p["itemCode"] == code or p["upc"] == code or p["id"] == code):
            return p
    return None

def do_status(ship_id, new_status, extra=None):
    user = st.session_state.user
    for i, s in enumerate(st.session_state.ships):
        if s["id"] == ship_id:
            updated = {**s, "status": new_status}
            if extra:
                updated.update(extra)
            if new_status == "Picking":
                updated["picker"] = user["name"]
            if new_status == "Packed":
                updated["packer"] = user["name"]
            if new_status in ("QC", "QC Passed"):
                updated["qcBy"] = user["name"]
            if new_status == "Scanned":
                updated["scannedBy"] = user["name"]
            if new_status == "Dispatched":
                updated["tracking"] = "FED" + str(random.randint(10**8, 10**9))
            hist = list(updated.get("history", []))
            hist.append({"a": new_status, "by": user["name"], "t": get_ts()})
            updated["history"] = hist
            st.session_state.ships[i] = updated
            return


# ══════════════════════════════════════════════════════════════════════════════
#  SEED DATA
# ══════════════════════════════════════════════════════════════════════════════
SEED_USERS = [
    {"id":1,"name":"Arjun Sharma","username":"admin","password":"fedus@123","role":"Admin","avatar":"AS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":2,"name":"Raju Kumar","username":"picker1","password":"pick@1","role":"Picker","avatar":"RK","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":3,"name":"Anita Singh","username":"packer1","password":"pack@1","role":"Packer","avatar":"AS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":4,"name":"Mohit Sharma","username":"qc1","password":"qc@1","role":"QC","avatar":"MS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":5,"name":"Rahul Verma","username":"scanner1","password":"scan@1","role":"Scanner","avatar":"RV","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":6,"name":"Deepak Mishra","username":"dispatch","password":"disp@1","role":"Dispatch","avatar":"DM","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":7,"name":"Suresh Gupta","username":"purchase","password":"buy@123","role":"Purchasing","avatar":"SG","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
    {"id":8,"name":"Kavita Sharma","username":"receiver1","password":"recv@1","role":"Receiver","avatar":"KS","phone":"","salary":"","shift":"Morning","joined":"","status":"Active"},
]

SEED_PRODUCTS = [
    {"id":"P001","sku":"FED-PC001","itemCode":"10211091","upc":"20054624","name":"Fedus 3 Pin AC Desktop C-13 Power Cord (Box) [PC001]","category":"Power Cable","hsn":"85444299","available":600,"reserved":428,"location":"A1-R1","supplier":"CPU TECH","mrp":999,"cost":99.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P002","sku":"FED-PC006","itemCode":"10223257","upc":"20054632","name":"Fedus 3 Pin AC Laptop Power Cord Cable Black (Box) [PC006]","category":"Power Cable","hsn":"85444299","available":200,"reserved":34,"location":"A1-R2","supplier":"CPU TECH","mrp":499,"cost":79.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P003","sku":"FED-HDMI-ARC","itemCode":"10278446","upc":"20719588","name":"Tech-X 2.0 Arc HDMI Cable (Box)","category":"HDMI Cable","hsn":"85444920","available":300,"reserved":80,"location":"B1-R1","supplier":"CPU TECH","mrp":499,"cost":99.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P004","sku":"FED-EXT-10A","itemCode":"10262322","upc":"20719197","name":"Fedus 10A Power Extension Cable (Box)","category":"Extension Cable","hsn":"85444220","available":150,"reserved":40,"location":"B2-R1","supplier":"CPU TECH","mrp":999,"cost":249.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P005","sku":"FED-CAT6","itemCode":"10285965","upc":"20719496","name":"Fedus Cat6 Ultra Fast LAN Ethernet Data Cable (Packet)","category":"LAN Cable","hsn":"85441990","available":200,"reserved":34,"location":"C1-R1","supplier":"CPU TECH","mrp":499,"cost":99.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P006","sku":"FED-2PIN","itemCode":"10279088","upc":"20719243","name":"Fedus 2 Pin Power Plug Extension Cable (Box)","category":"Extension Cable","hsn":"85044090","available":100,"reserved":22,"location":"C2-R1","supplier":"CPU TECH","mrp":499,"cost":69.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P007","sku":"FED-DP-4K","itemCode":"10285487","upc":"20719427","name":"Fedus 4K DisplayPort to DisplayPort Cable (Box)","category":"Display Cable","hsn":"85441990","available":80,"reserved":10,"location":"D1-R1","supplier":"CPU TECH","mrp":999,"cost":399.0,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
    {"id":"P008","sku":"FED-HDMI-IM","itemCode":"747270","upc":"","name":"Fedus TECH-X ARCUS HDMI 2.0 Cable 1.5M","category":"HDMI Cable","hsn":"85444220","available":500,"reserved":96,"location":"B1-R2","supplier":"CPU TECH","mrp":499,"cost":143.49,"qcVideo":"","packingVideo":"","notes":"","status":"Active"},
]

SEED_POS = [
    {"id":"43886110011939","roType":"Seller Hub STO","platform":"Blinkit","sellerNo":"65487","date":"2026-03-16","expectedDelivery":"2026-04-15","expiryDate":"2026-04-15","destination":"BCPL - Pune P3 Feeder Warehouse","destinationFull":"Gate No - 415, Nighoje, Khed Pune Nighoje - 410501, Pune 410501","buyerGST":"27AAFCG9846E1ZB","sellerGST":"07AUSPM5246Q1ZN","spocName":"Chandan Sharma","spocPhone":"8766358781","status":"Pending","totalQty":237,"grandTotal":22783,"taxableValue":19307.63,"igst":3475.37,"createdBy":"Admin",
     "items":[{"itemCode":"10211091","sku":"FED-PC001","upc":"20054624","name":"Fedus 3 Pin AC Desktop C-13 Power Cord (Box) [PC001]","hsn":"85444299","qty":203,"mrp":999,"baseCost":99,"taxableValue":17033.05,"igstRate":18,"igstAmt":3065.95,"total":20097},
              {"itemCode":"10223257","sku":"FED-PC006","upc":"20054632","name":"Fedus 3 Pin AC Laptop Power Cord Cable (Black) (Box) [PC006]","hsn":"85444299","qty":34,"mrp":499,"baseCost":79,"taxableValue":2274.58,"igstRate":18,"igstAmt":409.42,"total":2686}]},
    {"id":"1736010034095","roType":"Seller Hub STO","platform":"Blinkit","sellerNo":"65487","date":"2026-03-16","expectedDelivery":"2026-04-15","expiryDate":"2026-04-15","destination":"BCPL - Bengaluru B3 Feeder Warehouse","destinationFull":"Sy. No. 89P,90,91 Iggalur Village, Attibele Hobli, Anekal Taluk, Bengaluru, Karnataka 562106","buyerGST":"29AAFCG9846E1Z7","sellerGST":"07AUSPM5246Q1ZN","spocName":"Deepak Bisht","spocPhone":"9211232234","status":"Pending","totalQty":411,"grandTotal":49029,"taxableValue":41533.9,"igst":7495.1,"createdBy":"Admin",
     "items":[{"itemCode":"10211091","sku":"FED-PC001","upc":"20054624","name":"Fedus 3 Pin AC Desktop C-13 Power Cord (Box) [PC001]","hsn":"85444299","qty":225,"mrp":999,"baseCost":99,"taxableValue":18877.12,"igstRate":18,"igstAmt":3397.88,"total":22275},
              {"itemCode":"10278446","sku":"FED-HDMI-ARC","upc":"20719588","name":"Tech-X 2.0 Arc HDMI Cable (Box)","hsn":"85444920","qty":80,"mrp":499,"baseCost":99,"taxableValue":6711.86,"igstRate":18,"igstAmt":1208.14,"total":7920},
              {"itemCode":"10262322","sku":"FED-EXT-10A","upc":"20719197","name":"Fedus 10A Power Extension Cable (Box)","hsn":"85444220","qty":40,"mrp":999,"baseCost":249,"taxableValue":8474.58,"igstRate":18,"igstAmt":1485.42,"total":9960},
              {"itemCode":"10285965","sku":"FED-CAT6","upc":"20719496","name":"Fedus Cat6 Ultra Fast LAN Ethernet Data Cable (Packet)","hsn":"85441990","qty":34,"mrp":499,"baseCost":99,"taxableValue":2855.93,"igstRate":18,"igstAmt":514.07,"total":3366},
              {"itemCode":"10279088","sku":"FED-2PIN","upc":"20719243","name":"Fedus 2 Pin Power Plug Extension Cable (Box)","hsn":"85044090","qty":22,"mrp":499,"baseCost":69,"taxableValue":1288.14,"igstRate":18,"igstAmt":231.86,"total":1518},
              {"itemCode":"10285487","sku":"FED-DP-4K","upc":"20719427","name":"Fedus 4K DisplayPort to DisplayPort Cable (Box)","hsn":"85441990","qty":10,"mrp":999,"baseCost":399,"taxableValue":3381.36,"igstRate":18,"igstAmt":608.64,"total":3990}]},
    {"id":"MBIPO359587","roType":"Instamart PO","platform":"Instamart","sellerNo":"65487","date":"2026-03-17","expectedDelivery":"2026-04-05","expiryDate":"2026-04-08","destination":"BLR IM1","destinationFull":"Scootsy Logistics, Survey no 95/2, Anugondanahalli, Bangalore 562114","buyerGST":"29AAVCS1691R1Z1","sellerGST":"07AUSPM5246Q1ZN","spocName":"—","spocPhone":"—","status":"In Progress","totalQty":96,"grandTotal":16254.55,"taxableValue":13775.04,"igst":2479.51,"createdBy":"Admin",
     "items":[{"itemCode":"747270","sku":"FED-HDMI-IM","upc":"","name":"Fedus TECH-X ARCUS HDMI 2.0 Cable 1.5M","hsn":"85444220","qty":96,"mrp":499,"baseCost":143.49,"taxableValue":13775.04,"igstRate":18,"igstAmt":2479.51,"total":16254.55}]},
]

SEED_SHIPS = [
    {"id":"SHP-BLK001","poId":"MBIPO359587","platform":"Instamart","sku":"FED-HDMI-IM","itemCode":"747270","upc":"","product":"Fedus TECH-X ARCUS HDMI 2.0 Cable 1.5M","qty":96,"status":"Pending","priority":"High","picker":"","packer":"","qcBy":"","scannedBy":"","cartonId":"","createdOn":"2026-03-17","location":"B1-R2","tracking":"","mrp":499,"destination":"BLR IM1","labelPrinted":False,"history":[{"a":"Created from PO MBIPO359587","by":"Admin","t":"Mar 17, 4:19 PM"}]},
]


# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE INIT
# ══════════════════════════════════════════════════════════════════════════════
def init_state():
    defaults = {
        "user":      None,
        "page":      "dashboard",
        "products":  [p.copy() for p in SEED_PRODUCTS],
        "pos":       [p.copy() for p in SEED_POS],
        "ships":     [s.copy() for s in SEED_SHIPS],
        "cartons":   [],
        "grns":      [],
        "employees": [u.copy() for u in SEED_USERS if u["role"] != "Admin"],
        # UI state helpers
        "po_n_items":     1,    # number of items in new-PO form
        "show_po_form":   False,
        "show_ship_form": False,
        "edit_product":   None,
        "show_prod_form": False,
        "active_carton":  None,
        "scan_log":       [],
    }
    for k, v in defaults.items():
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
            <div style="background:linear-gradient(135deg,#E11D48,#9333EA);width:56px;height:56px;border-radius:14px;
                display:inline-flex;align-items:center;justify-content:center;font-size:28px;color:#fff;font-weight:900;margin-bottom:10px;">F</div>
            <div style="font-size:28px;font-weight:900;color:#FAFAF9;letter-spacing:-1px;">Feory</div>
            <div style="font-size:11px;color:#57534E;letter-spacing:2px;">FEDUS INVENTORY SYSTEM</div>
            <div style="color:#57534E;font-size:12px;margin-top:5px;">Smart Warehouse. Smart Execution.</div>
        </div>""", unsafe_allow_html=True)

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
        st.markdown('<div style="font-size:11px;color:#57534E;font-weight:700;letter-spacing:1px;margin-bottom:8px;">DEMO ACCOUNTS</div>', unsafe_allow_html=True)
        demo = [("Admin","admin","fedus@123"),("Picker","picker1","pick@1"),("Packer","packer1","pack@1"),
                ("QC","qc1","qc@1"),("Scanner","scanner1","scan@1"),("Dispatch","dispatch","disp@1")]
        cols = st.columns(3)
        for i, (role, un, pw) in enumerate(demo):
            c = ROLE_COLOR.get(role, "#888")
            with cols[i % 3]:
                st.markdown(f"""<div style="background:{c}18;border:1px solid {c}33;border-radius:8px;
                    padding:8px 10px;margin-bottom:6px;">
                    <div style="color:{c};font-size:11px;font-weight:700;">{role}</div>
                    <div style="color:#57534E;font-size:10px;">{un} / {pw}</div></div>""",
                    unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR  (role-based navigation)
# ══════════════════════════════════════════════════════════════════════════════
NAV_ITEMS = {
    "Admin":     [("dashboard","⚡","Dashboard"),("pos","📋","PO Manager"),("shipments","🚚","Shipments"),
                  ("grn","📬","GRN / Inbound"),("products","🏪","Products"),("employees","👥","Employees")],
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
        <div style="display:flex;align-items:center;gap:10px;padding:4px 0 16px;border-bottom:1px solid #1C1917;margin-bottom:14px;">
            <div style="width:34px;height:34px;background:linear-gradient(135deg,#E11D48,#9333EA);border-radius:9px;
                display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:900;color:#fff;flex-shrink:0;">F</div>
            <div>
                <div style="font-weight:900;font-size:15px;color:#FAFAF9;letter-spacing:-.5px;">Feory</div>
                <div style="font-size:9px;color:#57534E;">FEDUS WMS v6</div>
            </div>
        </div>""", unsafe_allow_html=True)

        nav = NAV_ITEMS.get(user["role"], [])
        for page_id, icon, label in nav:
            active = st.session_state.page == page_id
            btn_style = f"background:{rc}18;border-left:2px solid {rc};color:{rc};" if active else "background:transparent;color:#78716C;"
            if st.button(f"{icon}  {label}", key=f"nav_{page_id}",
                         use_container_width=True,
                         help=label):
                st.session_state.page = page_id
                st.rerun()

        st.markdown("---")
        # User info
        low_stock = [p for p in st.session_state.products if p["available"] - p.get("reserved",0) < 50]
        if low_stock:
            st.markdown(f'<div style="background:#DC262614;border:1px solid #DC262633;border-radius:7px;padding:5px 10px;font-size:11px;color:#FCA5A5;font-weight:600;margin-bottom:8px;">⚠️ {len(low_stock)} Low Stock Items</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:8px;padding:6px 4px;">
            <div style="width:30px;height:30px;border-radius:50%;background:{rc}22;border:1.5px solid {rc};
                display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;color:{rc};flex-shrink:0;">{user["avatar"]}</div>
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

    # Workflow KPIs
    flow = [
        ("📋","PO", len([p for p in pos if p["status"] != "Completed"]),"#0891B2"),
        ("⏳","Pending", len([s for s in ships if s["status"] in ("Pending","Picking")]),"#EA580C"),
        ("🧺","Picked",  len([s for s in ships if s["status"] == "Picked"]),"#2563EB"),
        ("🔍","QC",      len([s for s in ships if s["status"] in ("QC","QC Passed")]),"#F59E0B"),
        ("📦","Packed",  len([s for s in ships if s["status"] in ("Packing","Packed")]),"#16A34A"),
        ("📷","Scanned", len([s for s in ships if s["status"] == "Scanned"]),"#0891B2"),
        ("🚀","Dispatched",len([s for s in ships if s["status"] == "Dispatched"]),"#9333EA"),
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
                <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                        <span style="font-weight:900;font-size:14px;color:#FAFAF9;">{po["id"]}</span>
                        &nbsp;{plat_badge(po["platform"])}&nbsp;{status_badge(po["status"])}
                        <div style="font-size:11px;color:#78716C;margin-top:4px;">
                            📍 {po["destination"]} &nbsp;·&nbsp; 📦 <b style="color:#FAFAF9">{po["totalQty"]} units</b>
                            &nbsp;·&nbsp; 💰 <b style="color:#16A34A">{fmt_inr(po["grandTotal"])}</b>
                            &nbsp;·&nbsp; 🚚 Due <b style="color:#EA580C">{po["expectedDelivery"]}</b>
                        </div>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-label">⚠️ Low Stock Alert</div>', unsafe_allow_html=True)
        low = [p for p in products if p["available"] - p.get("reserved",0) < 50]
        if not low:
            st.success("Sab theek hai ✅")
        for p in low:
            real = p["available"] - p.get("reserved", 0)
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
        st.markdown(f'<span style="color:#78716C;font-size:13px;">{len(ss.pos)} Purchase Orders &nbsp;·&nbsp; Total: <b style="color:#16A34A">{fmt_inr(total_val)}</b></span>', unsafe_allow_html=True)
    with c2:
        if st.button("+ New PO", type="primary", use_container_width=True):
            ss.show_po_form = not ss.show_po_form
            ss.po_n_items = 1

    # ── New PO Form ──────────────────────────────────────────────────────────
    if ss.show_po_form:
        st.markdown("---")
        with st.form("new_po_form"):
            st.markdown("**📋 New Purchase Order**")
            r1 = st.columns(4)
            po_id   = r1[0].text_input("PO / RO Number *", placeholder="43886110011939")
            platform= r1[1].selectbox("Platform", PLATFORMS)
            ro_type = r1[2].selectbox("RO Type", RO_TYPES)
            po_date = r1[3].text_input("PO Date", value=today())

            r2 = st.columns(4)
            exp_del  = r2[0].text_input("Expected Delivery", placeholder="2026-04-15")
            dest     = r2[1].text_input("Destination", placeholder="BCPL - Pune P3")
            spoc_name= r2[2].text_input("SPOC Name", placeholder="Chandan Sharma")
            spoc_ph  = r2[3].text_input("SPOC Phone", placeholder="8766358781")

            r3 = st.columns(2)
            buyer_gst = r3[0].text_input("Buyer GST", placeholder="27AAFCG9846E1ZB")
            seller_gst= r3[1].text_input("Seller GST", value="07AUSPM5246Q1ZN")
            dest_full = st.text_input("Full Address", placeholder="Full delivery address...")

            st.markdown("**Items**")
            items_data = []
            for i in range(ss.po_n_items):
                st.markdown(f"*Item {i+1}*")
                ic1, ic2, ic3, ic4, ic5, ic6, ic7 = st.columns([1.5,1.5,1.5,3,0.8,0.9,0.9])
                item_code = ic1.text_input("Item Code", key=f"ic_{i}", placeholder="10211091")
                sku       = ic2.text_input("SKU", key=f"sk_{i}", placeholder="FED-PC001")
                upc       = ic3.text_input("UPC", key=f"up_{i}", placeholder="20054624")
                name      = ic4.text_input("Product Name", key=f"nm_{i}", placeholder="Product naam...")
                qty       = ic5.number_input("Qty", key=f"qt_{i}", min_value=1, value=1)
                mrp       = ic6.number_input("MRP", key=f"mr_{i}", min_value=0, value=0)
                cost      = ic7.number_input("Cost", key=f"cs_{i}", min_value=0.0, value=0.0, step=0.01)
                items_data.append({"itemCode":item_code,"sku":sku,"upc":upc,"name":name,
                                   "qty":int(qty),"mrp":float(mrp),"baseCost":float(cost),"hsn":"85444299"})

            btn_cols = st.columns([1,1,3])
            add_item = btn_cols[0].form_submit_button("+ Add Item")
            save_po  = btn_cols[1].form_submit_button("✅ Save PO", type="primary")
            cancel   = btn_cols[2].form_submit_button("Cancel")

            if add_item:
                ss.po_n_items += 1
                st.rerun()
            if cancel:
                ss.show_po_form = False
                ss.po_n_items   = 1
                st.rerun()
            if save_po:
                if not po_id:
                    st.error("PO ID required")
                else:
                    items_final = []
                    for it in items_data:
                        if not it["name"] and not it["itemCode"]:
                            continue
                        base       = it["qty"] * it["baseCost"]
                        igst_amt   = round(base * 0.18, 2)
                        total      = round(base * 1.18, 2)
                        it.update({"taxableValue":round(base,2),"igstRate":18,"igstAmt":igst_amt,"total":total})
                        items_final.append(it)
                        # Auto-save unknown products
                        if it["itemCode"] and not find_product(it["itemCode"]):
                            ss.products.append({
                                "id":gen_id("P"),"sku":it["sku"] or it["itemCode"],"itemCode":it["itemCode"],
                                "upc":it["upc"],"name":it["name"],"category":"Other","hsn":it["hsn"],
                                "available":0,"reserved":0,"location":"","supplier":"CPU TECH",
                                "mrp":it["mrp"],"cost":it["baseCost"],"qcVideo":"","packingVideo":"","notes":"","status":"Active"
                            })

                    total_qty    = sum(x["qty"] for x in items_final)
                    grand_total  = round(sum(x["total"] for x in items_final), 2)
                    taxable_val  = round(sum(x["taxableValue"] for x in items_final), 2)
                    igst_total   = round(sum(x["igstAmt"] for x in items_final), 2)

                    new_po = {"id":po_id,"roType":ro_type,"platform":platform,"date":po_date,
                              "expectedDelivery":exp_del,"destination":dest,"destinationFull":dest_full,
                              "sellerGST":seller_gst,"buyerGST":buyer_gst,"spocName":spoc_name,
                              "spocPhone":spoc_ph,"status":"Pending","totalQty":total_qty,
                              "grandTotal":grand_total,"taxableValue":taxable_val,"igst":igst_total,
                              "items":items_final,"createdBy":user["name"]}
                    ss.pos.insert(0, new_po)
                    ss.show_po_form = False
                    ss.po_n_items   = 1
                    st.success(f"✅ PO saved: {po_id}")
                    st.rerun()

    # ── PO List ──────────────────────────────────────────────────────────────
    for po in ss.pos:
        pc = PLATFORM_COLOR.get(po["platform"], "#888")
        status_c = {"Completed":"#DCFCE7","In Progress":"#DBEAFE","Pending":"#FFF7ED"}.get(po["status"],"#FFF7ED")
        status_t = {"Completed":"#14532D","In Progress":"#1D4ED8","Pending":"#9A3412"}.get(po["status"],"#9A3412")

        with st.expander(f"**{po['id']}** — {PLATFORM_ICON.get(po['platform'],'')} {po['platform']} &nbsp; | &nbsp; 📦 {po['totalQty']} units &nbsp; | &nbsp; {fmt_inr(po['grandTotal'])} &nbsp; | &nbsp; {po['status']}"):
            col1, col2 = st.columns([4, 1])
            with col1:
                meta = [("RO Type",po.get("roType","—")),("Date",po["date"]),("Due",po["expectedDelivery"]),
                        ("SPOC",po.get("spocName","—")),("SPOC Ph",po.get("spocPhone","—")),
                        ("Buyer GST",po.get("buyerGST","—")),("Seller GST",po.get("sellerGST","—"))]
                meta_cols = st.columns(4)
                for j, (lbl, val) in enumerate(meta):
                    if val and val != "—":
                        meta_cols[j % 4].markdown(f'<div style="background:#292524;border-radius:7px;padding:5px 9px;margin-bottom:6px;"><div style="font-size:9px;color:#57534E;font-weight:700;">{lbl}</div><div style="font-size:11px;font-weight:600;color:#A8A29E;">{val}</div></div>', unsafe_allow_html=True)
            with col2:
                if po["status"] == "Pending":
                    if st.button("🚚 Create Shipments", key=f"cs_{po['id']}", type="primary"):
                        create_ships_from_po(po)
                        st.rerun()

            # Items table
            if po.get("items"):
                df = pd.DataFrame([{
                    "Item Code": it["itemCode"], "SKU": it["sku"], "Product": it["name"][:35],
                    "Qty": it["qty"], "MRP": fmt_inr(it["mrp"]), "Landing": fmt_inr(it["baseCost"]),
                    "IGST": fmt_inr(round(it.get("igstAmt",0))), "Total": fmt_inr(it["total"])
                } for it in po["items"]])
                st.dataframe(df, use_container_width=True, hide_index=True)
            st.markdown(f'<div style="font-size:12px;color:#78716C;">📍 {po.get("destinationFull","")}</div>', unsafe_allow_html=True)


def create_ships_from_po(po):
    user = st.session_state.user
    new_ships = []
    for it in po["items"]:
        prod = find_product(it.get("sku","") or it.get("itemCode",""))
        s = {
            "id":gen_id("SHP-"),"poId":po["id"],"platform":po["platform"],
            "sku":it.get("sku","") or it.get("itemCode",""),"itemCode":it.get("itemCode",""),
            "upc":it.get("upc",""),"product":it["name"],"qty":it["qty"],
            "status":"Pending","priority":"High","picker":"","packer":"","qcBy":"",
            "scannedBy":"","cartonId":"","createdOn":today(),
            "location":prod["location"] if prod else "","tracking":"","mrp":it.get("mrp",0),
            "destination":po["destination"],"labelPrinted":False,
            "history":[{"a":f"Created from PO {po['id']}","by":user["name"],"t":get_ts()}]
        }
        new_ships.append(s)
    st.session_state.ships = new_ships + st.session_state.ships
    for i, p in enumerate(st.session_state.pos):
        if p["id"] == po["id"]:
            st.session_state.pos[i] = {**p, "status":"In Progress"}
            break
    st.success(f"🚚 {len(new_ships)} shipments created from {po['id']}")


# ══════════════════════════════════════════════════════════════════════════════
#  SHIPMENTS (Admin)
# ══════════════════════════════════════════════════════════════════════════════
def page_shipments():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 🚚 Shipments")
    c1, c2 = st.columns([3,1])
    with c1:
        st.markdown(f'<span style="color:#78716C;">{len(ss.ships)} shipments</span>', unsafe_allow_html=True)
    with c2:
        if st.button("+ New Shipment", type="primary", use_container_width=True):
            ss.show_ship_form = not ss.show_ship_form

    if ss.show_ship_form:
        with st.form("new_ship_form"):
            c1, c2, c3 = st.columns(3)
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
                        "poId":"","platform":"","itemCode":prod["itemCode"] if prod else "",
                        "upc":prod["upc"] if prod else "","createdOn":today(),
                        "location":prod["location"] if prod else "","tracking":"",
                        "mrp":prod["mrp"] if prod else 0,"destination":"","labelPrinted":False,
                        "history":[{"a":"Created","by":user["name"],"t":get_ts()}]
                    })
                    ss.show_ship_form = False
                    st.success("🚚 Shipment created!")
                    st.rerun()

    # Filter row
    sf1, sf2, sf3 = st.columns(3)
    flt_status   = sf1.selectbox("Filter Status", ["All"] + SHIP_FLOW, key="shp_flt_s")
    flt_platform = sf2.selectbox("Filter Platform", ["All"] + PLATFORMS, key="shp_flt_p")
    flt_search   = sf3.text_input("Search (ID / SKU / Product)", key="shp_search")

    ships = ss.ships
    if flt_status   != "All":      ships = [s for s in ships if s["status"] == flt_status]
    if flt_platform != "All":      ships = [s for s in ships if s.get("platform") == flt_platform]
    if flt_search:
        q = flt_search.lower()
        ships = [s for s in ships if q in s["id"].lower() or q in s["sku"].lower() or q in s["product"].lower()]

    for s in ships:
        sc_ = SC.get(s["status"], "#888")
        pc_ = PC.get(s["priority"], "#888")
        col1, col2 = st.columns([4,1])
        with col1:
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
                    {f' &nbsp;·&nbsp; 📦 <b style="color:#F59E0B">{s["cartonId"]}</b>' if s.get("cartonId") else ""}
                    {f' &nbsp;·&nbsp; 🚚 {s["tracking"]}' if s.get("tracking") else ""}
                    {f' &nbsp;·&nbsp; PO: {s["poId"]}' if s.get("poId") else ""}
                </div>
            </div>""", unsafe_allow_html=True)
        with col2:
            if s["status"] != "Dispatched":
                new_s = st.selectbox("Update", ["—"] + [x for x in SHIP_FLOW if x != s["status"]],
                                     key=f"upd_{s['id']}", label_visibility="collapsed")
                if new_s and new_s != "—":
                    do_status(s["id"], new_s)
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PRODUCTS
# ══════════════════════════════════════════════════════════════════════════════
def page_products():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 🏪 Products")

    # Search + barcode
    c1, c2 = st.columns(2)
    with c1:
        search = st.text_input("🔍 Search (SKU / Item Code / UPC / Name)", key="prod_search")
    with c2:
        bc_val = st.text_input("📷 Barcode / UPC Scan", key="prod_bc", placeholder="Scan or type barcode...")
        if bc_val:
            found = find_product(bc_val)
            if found:
                real = found["available"] - found.get("reserved",0)
                st.success(f"✅ {found['name']} &nbsp; | &nbsp; Stock: **{real}** &nbsp; | &nbsp; {found['location']}")
            else:
                st.error(f"❌ Product not found: {bc_val}")

    header_cols = st.columns([3,1,1])
    header_cols[0].markdown(f'<span style="color:#78716C;font-size:13px;">{len(ss.products)} products</span>', unsafe_allow_html=True)
    if user["role"] == "Admin":
        if header_cols[2].button("+ Add Product", type="primary"):
            ss.edit_product  = {}
            ss.show_prod_form = True

    filtered = ss.products
    if search:
        q = search.lower()
        filtered = [p for p in filtered if q in " ".join([p["name"],p["sku"],p.get("itemCode",""),p.get("upc",""),p["category"]]).lower()]

    # Edit/Add form
    if ss.show_prod_form:
        ep = ss.edit_product or {}
        with st.form("prod_form"):
            st.markdown(f"**{'✏️ Edit' if ep.get('id') else '➕ New'} Product**")
            r1 = st.columns(3)
            sku      = r1[0].text_input("SKU *", value=ep.get("sku",""), placeholder="FED-PC001")
            item_code= r1[1].text_input("Item Code", value=ep.get("itemCode",""), placeholder="10211091")
            upc      = r1[2].text_input("UPC / Barcode", value=ep.get("upc",""), placeholder="20054624")

            r2 = st.columns([3,1])
            name     = r2[0].text_input("Product Name *", value=ep.get("name",""), placeholder="Fedus Power Cord...")
            cat_idx  = CATEGORIES.index(ep["category"]) if ep.get("category") in CATEGORIES else 0
            category = r2[1].selectbox("Category", CATEGORIES, index=cat_idx)

            r3 = st.columns(4)
            hsn      = r3[0].text_input("HSN Code", value=ep.get("hsn","85444299"))
            location = r3[1].text_input("Location", value=ep.get("location",""), placeholder="A1-R1")
            supplier = r3[2].text_input("Supplier", value=ep.get("supplier","CPU TECH"))
            status_p = r3[3].selectbox("Status", ["Active","Inactive"], index=0 if ep.get("status","Active")=="Active" else 1)

            r4 = st.columns(3)
            mrp      = r4[0].number_input("MRP ₹", value=float(ep.get("mrp",0)), min_value=0.0)
            cost     = r4[1].number_input("Cost ₹", value=float(ep.get("cost",0)), min_value=0.0, step=0.01)
            available= r4[2].number_input("Stock Qty", value=int(ep.get("available",0)), min_value=0)

            qc_video  = st.text_input("🎥 QC Video URL", value=ep.get("qcVideo",""), placeholder="https://youtube.com/...")
            pack_video= st.text_input("📦 Packing Video URL", value=ep.get("packingVideo",""), placeholder="https://youtube.com/...")
            notes_p   = st.text_input("Notes", value=ep.get("notes",""), placeholder="Special handling instructions...")

            sb1, sb2 = st.columns([1,3])
            save = sb1.form_submit_button("Save", type="primary")
            canc = sb2.form_submit_button("Cancel")

            if canc:
                ss.show_prod_form = False
                ss.edit_product   = None
                st.rerun()
            if save:
                if not sku or not name:
                    st.error("SKU and Name required")
                else:
                    prod_data = {"sku":sku,"itemCode":item_code,"upc":upc,"name":name,
                                 "category":category,"hsn":hsn,"available":int(available),
                                 "location":location,"supplier":supplier,"mrp":float(mrp),
                                 "cost":float(cost),"qcVideo":qc_video,"packingVideo":pack_video,
                                 "notes":notes_p,"status":status_p}
                    if ep.get("id"):
                        prod_data["id"]       = ep["id"]
                        prod_data["reserved"] = ep.get("reserved",0)
                        ss.products = [prod_data if p["id"]==ep["id"] else p for p in ss.products]
                        st.success("✅ Product updated!")
                    else:
                        prod_data["id"]       = gen_id("P")
                        prod_data["reserved"] = 0
                        ss.products.insert(0, prod_data)
                        st.success("✅ Product added!")
                    ss.show_prod_form = False
                    ss.edit_product   = None
                    st.rerun()

    # Products table
    if filtered:
        df_data = []
        for p in filtered:
            real = p["available"] - p.get("reserved",0)
            df_data.append({
                "Product":   p["name"][:40],
                "Item Code": p.get("itemCode","—"),
                "SKU":       p["sku"],
                "UPC":       p.get("upc","—"),
                "Category":  p["category"],
                "Stock":     real,
                "Location":  p.get("location","—"),
                "MRP":       fmt_inr(p["mrp"]),
                "Status":    "⚠️ LOW" if real < 50 else "✅ OK",
            })
        df = pd.DataFrame(df_data)
        selected = st.dataframe(df, use_container_width=True, hide_index=True,
                                on_select="rerun", selection_mode="single-row")
        if user["role"] == "Admin" and selected and selected.selection.rows:
            idx = selected.selection.rows[0]
            if st.button(f"✏️ Edit: {filtered[idx]['name'][:30]}", type="secondary"):
                ss.edit_product   = filtered[idx]
                ss.show_prod_form = True
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PICK VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_pick():
    ships = st.session_state.ships
    mine  = [s for s in ships if s["status"] in ("Pending","Picking")]

    st.markdown("### 🧺 Pick List")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("⏳ To Pick",  len([s for s in ships if s["status"]=="Pending"]))
    c2.metric("🔵 Picking",  len([s for s in ships if s["status"]=="Picking"]))
    c3.metric("✅ Picked",   len([s for s in ships if s["status"]=="Picked"]))
    c4.metric("📦 Total Units", sum(s["qty"] for s in mine))

    if not mine:
        st.success("✅ Sab pick ho gaya! 🎉")
        return

    for s in mine:
        sc_ = SC.get(s["status"],"#888")
        pc_ = PC.get(s["priority"],"#888")
        prod = find_product(s.get("itemCode","") or s["sku"])

        c1, c2 = st.columns([4,1])
        with c1:
            st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                <div style="font-weight:800;font-size:14px;color:#FAFAF9;margin-bottom:5px;">{s["product"]}</div>
                <div style="display:flex;gap:12px;font-size:12px;color:#78716C;flex-wrap:wrap;margin-bottom:6px;">
                    <span>📋 {s["id"]}</span>
                    {f'<span>Item: <b style="color:#F59E0B">{s["itemCode"]}</b></span>' if s.get("itemCode") else ""}
                    {f'<span>UPC: <b style="color:#0891B2">{s["upc"]}</b></span>' if s.get("upc") else ""}
                    <span>Qty: <b style="color:#FAFAF9;font-size:18px;">{s["qty"]}</b></span>
                    <span>📍 <b style="color:#D97706;font-size:15px;">{s.get("location") or (prod["location"] if prod else "Check master")}</b></span>
                </div>
                <div>
                    {status_badge(s["status"])}
                    <span class="tag" style="background:{pc_}22;color:{pc_};margin-left:5px;">{s["priority"]}</span>
                    {plat_badge(s.get("platform","")) if s.get("platform") else ""}
                </div>
                {f'<div style="margin-top:6px;"><a href="{prod["qcVideo"]}" target="_blank" style="color:#F59E0B;font-size:11px;">🎥 QC Video</a></div>' if prod and prod.get("qcVideo") else ""}
            </div>""", unsafe_allow_html=True)
        with c2:
            if s["status"] == "Pending":
                if st.button("🧺 Start", key=f"pick_st_{s['id']}", use_container_width=True, type="primary"):
                    do_status(s["id"], "Picking")
                    st.rerun()
            elif s["status"] == "Picking":
                if st.button("✅ Picked!", key=f"pick_dn_{s['id']}", use_container_width=True, type="primary"):
                    do_status(s["id"], "Picked")
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  LABEL PRINTER (Picker)
# ══════════════════════════════════════════════════════════════════════════════
def page_label_printer():
    ships = st.session_state.ships
    st.markdown("### 🏷️ Print Label")
    st.markdown('<span style="color:#78716C;font-size:13px;">Kisi bhi shipment ka label print karo — product pick karne ke baad lagao</span>', unsafe_allow_html=True)

    search = st.text_input("🔍 Search shipment ID, SKU, product naam", key="lbl_search")
    filtered = ships
    if search:
        q = search.lower()
        filtered = [s for s in filtered if q in s["id"].lower() or q in s["sku"].lower() or q in s["product"].lower()]

    for s in filtered:
        pc_ = PC.get(s["priority"],"#888")
        c1, c2 = st.columns([4,1])
        with c1:
            st.markdown(f"""<div class="fc">
                <div style="font-weight:700;font-size:13px;color:#FAFAF9;margin-bottom:2px;">{s["product"]}</div>
                <div style="font-size:11px;color:#78716C;">
                    {s["id"]} &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9">{s["qty"]}</b>
                    {f' &nbsp;·&nbsp; Item: {s["itemCode"]}' if s.get("itemCode") else ""}
                    {f' &nbsp;·&nbsp; UPC: {s["upc"]}' if s.get("upc") else ""}
                    {f' &nbsp;·&nbsp; 📍 {s["location"]}' if s.get("location") else ""}
                </div>
            </div>""", unsafe_allow_html=True)
        with c2:
            label_html = f"""
            <html><body style="font-family:sans-serif;padding:20px;max-width:340px;">
            <h2 style="letter-spacing:2px;border:2px dashed #333;padding:10px;">{s["id"]}</h2>
            <p><b>{s["product"]}</b><br>SKU: {s["sku"]}
            {f'<br>Item Code: {s["itemCode"]}' if s.get("itemCode") else ""}
            {f'<br>UPC: {s["upc"]}' if s.get("upc") else ""}</p>
            <table style="width:100%;border-collapse:collapse;">
            <tr><td style="background:#f5f5f5;padding:6px;font-size:12px;"><b>QTY</b><br>{s["qty"]}</td>
                <td style="background:#f5f5f5;padding:6px;font-size:12px;"><b>MRP</b><br>₹{s["mrp"]}</td>
                <td style="background:#f5f5f5;padding:6px;font-size:12px;"><b>LOC</b><br>{s.get("location","—")}</td></tr>
            <tr><td colspan="3" style="background:#f5f5f5;padding:6px;font-size:12px;"><b>DEST</b>: {s.get("destination","—")}</td></tr>
            {f'<tr><td colspan="3" style="background:#e0f0ff;padding:6px;font-size:11px;"><b>PO:</b> {s["poId"]} · {s.get("platform","")}</td></tr>' if s.get("poId") else ""}
            </table>
            <p style="font-size:9px;text-align:center;margin-top:10px;">Feory WMS · FEDUS · {s["id"]}</p>
            </body></html>"""
            st.download_button("🏷️ Download Label",
                               data=label_html.encode(),
                               file_name=f"label_{s['id']}.html",
                               mime="text/html",
                               key=f"lbl_dl_{s['id']}",
                               use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  QC VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_qc():
    ships = st.session_state.ships
    to_qc = [s for s in ships if s["status"] == "Picked"]
    in_qc = [s for s in ships if s["status"] == "QC"]
    passed= [s for s in ships if s["status"] == "QC Passed"]

    st.markdown("### 🔍 QC Check")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📬 Picked — QC Karo", len(to_qc))
    c2.metric("🔍 QC In Progress",   len(in_qc))
    c3.metric("✅ QC Passed",        len(passed))
    c4.metric("📦 Total in Packing", len([s for s in ships if s["status"] in ("Packing","Packed")]))

    if not to_qc and not in_qc:
        st.success("✅ Koi pending QC nahi!")
    
    QC_CHECKLIST = ["✅ Product sahi hai — SKU / Item Code / UPC match karo",
                    "✅ MRP sahi hai — packaging pe check karo",
                    "✅ Product damage nahi hai",
                    "✅ Barcode/UPC label sahi hai",
                    "✅ Quantity sahi hai",
                    "✅ Manufacturing / Expiry date check karo (if applicable)"]

    def qc_card(s, action_label, action_fn, action_color):
        prod = find_product(s.get("itemCode","") or s["sku"])
        c1, c2 = st.columns([4,1])
        with c1:
            checks_html = "".join(f'<div style="font-size:12px;color:#A8A29E;padding:2px 0;">{c}</div>' for c in QC_CHECKLIST)
            vid_html = f'<a href="{prod["qcVideo"]}" target="_blank" style="display:inline-flex;gap:6px;align-items:center;padding:7px 13px;background:#F59E0B22;border:1px solid #F59E0B44;border-radius:8px;color:#FDE68A;font-size:12px;font-weight:600;text-decoration:none;margin-top:6px;">🎥 QC Video Dekho — {prod["name"][:25]}</a>' if prod and prod.get("qcVideo") else '<div style="font-size:11px;color:#57534E;margin-top:4px;">ℹ️ QC video nahi hai — Products section mein add karo</div>'
            sc_ = SC.get(s["status"],"#888")
            st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                <div style="font-weight:800;font-size:14px;color:#FAFAF9;margin-bottom:5px;">{s["product"]}</div>
                <div style="font-size:12px;color:#78716C;margin-bottom:8px;">
                    📋 {s["id"]} &nbsp;·&nbsp; SKU: {s["sku"]}
                    &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9;font-size:16px;">{s["qty"]}</b>
                    {f' &nbsp;·&nbsp; MRP: {fmt_inr(s["mrp"])}' if s.get("mrp") else ""}
                </div>
                <div style="background:#292524;border-radius:8px;padding:10px 12px;margin-bottom:8px;">
                    <div style="font-size:10px;font-weight:700;color:#F59E0B;letter-spacing:1px;margin-bottom:7px;">🔍 QC CHECKLIST</div>
                    {checks_html}
                </div>
                {vid_html}
            </div>""", unsafe_allow_html=True)
        with c2:
            if st.button(action_label, key=f"qc_{s['id']}", use_container_width=True, type="primary"):
                action_fn()
                st.rerun()

    if to_qc:
        st.markdown('<div class="section-label">📬 Picked — QC Shuru Karo</div>', unsafe_allow_html=True)
        for s in to_qc:
            qc_card(s, "🔍 Start QC", lambda sid=s["id"]: do_status(sid,"QC"), "#F59E0B")

    if in_qc:
        st.markdown('<div class="section-label">🔍 QC In Progress — Check Karo</div>', unsafe_allow_html=True)
        for s in in_qc:
            qc_card(s, "✅ QC Pass", lambda sid=s["id"]: do_status(sid,"QC Passed"), "#84CC16")

    if passed:
        st.markdown('<div class="section-label">✅ QC Passed — Packing Ke Liye Ready</div>', unsafe_allow_html=True)
        for s in passed:
            st.markdown(f"""<div class="fc" style="opacity:.75;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:600;color:#FAFAF9;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · QC by {s.get("qcBy","—")}</div>
                    </div>
                    {status_badge("QC Passed")}
                </div>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PACKING VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_pack():
    ships   = st.session_state.ships
    to_pack = [s for s in ships if s["status"] == "QC Passed"]
    packing = [s for s in ships if s["status"] == "Packing"]
    packed  = [s for s in ships if s["status"] == "Packed"]

    st.markdown("### 📦 Packing")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("✅ QC Passed — Pack Karo", len(to_pack))
    c2.metric("📦 Packing",              len(packing))
    c3.metric("✅ Packed Done",          len(packed))
    c4.metric("📷 Scanned",             len([s for s in ships if s["status"]=="Scanned"]))

    PACK_CHECKLIST = ["📦 Sahi size box use karo","🔒 Seal properly karo — tape sahi se lagao",
                      "🏷️ UPC barcode label bahar chipkao","📋 MRP label visible hona chahiye",
                      "⚠️ Fragile items ko bubble wrap karo","✅ Final count check karo"]

    def pack_card(s, action_label, action_fn, action_color):
        prod = find_product(s.get("itemCode","") or s["sku"])
        c1, c2 = st.columns([4,1])
        with c1:
            checks_html = "".join(f'<div style="font-size:12px;color:#A8A29E;padding:2px 0;">{c}</div>' for c in PACK_CHECKLIST)
            vid_html = f'<a href="{prod["packingVideo"]}" target="_blank" style="display:inline-flex;gap:6px;align-items:center;padding:7px 13px;background:#16A34A22;border:1px solid #16A34A44;border-radius:8px;color:#86EFAC;font-size:12px;font-weight:600;text-decoration:none;margin-top:6px;">🎥 Packing Video Dekho — {prod["name"][:25]}</a>' if prod and prod.get("packingVideo") else '<div style="font-size:11px;color:#57534E;margin-top:4px;">ℹ️ Packing video nahi hai</div>'
            notes_html = f'<div style="font-size:11px;color:#FDE68A;margin-top:6px;background:#F59E0B11;padding:5px 9px;border-radius:7px;">⚠️ {prod["notes"]}</div>' if prod and prod.get("notes") else ""
            sc_ = SC.get(s["status"],"#888")
            st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                <div style="font-weight:800;font-size:14px;color:#FAFAF9;margin-bottom:5px;">{s["product"]}</div>
                <div style="font-size:12px;color:#78716C;margin-bottom:8px;">
                    📋 {s["id"]} &nbsp;·&nbsp; SKU: {s["sku"]}
                    &nbsp;·&nbsp; Pack Qty: <b style="color:#FAFAF9;font-size:16px;">{s["qty"]}</b>
                    {f' &nbsp;·&nbsp; 🔍 QC: <b style="color:#84CC16">{s["qcBy"]}</b>' if s.get("qcBy") else ""}
                </div>
                <div style="background:#292524;border-radius:8px;padding:10px 12px;margin-bottom:8px;">
                    <div style="font-size:10px;font-weight:700;color:#16A34A;letter-spacing:1px;margin-bottom:7px;">📦 PACKING CHECKLIST</div>
                    {checks_html}
                </div>
                {vid_html}{notes_html}
            </div>""", unsafe_allow_html=True)
        with c2:
            if st.button(action_label, key=f"pack_{s['id']}", use_container_width=True, type="primary"):
                action_fn()
                st.rerun()

    if not to_pack and not packing:
        st.success("✅ Koi pending packing nahi!")

    if to_pack:
        st.markdown('<div class="section-label">✅ QC Passed — Packing Shuru Karo</div>', unsafe_allow_html=True)
        for s in to_pack:
            pack_card(s, "📦 Start Packing", lambda sid=s["id"]: do_status(sid,"Packing"), "#D97706")

    if packing:
        st.markdown('<div class="section-label">📦 Packing In Progress</div>', unsafe_allow_html=True)
        for s in packing:
            pack_card(s, "✅ Packed!", lambda sid=s["id"]: do_status(sid,"Packed"), "#16A34A")

    if packed:
        st.markdown('<div class="section-label">✅ Packed — Scanning Ke Liye Ready</div>', unsafe_allow_html=True)
        for s in packed:
            st.markdown(f"""<div class="fc" style="opacity:.75;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:600;color:#FAFAF9;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · Packed by {s.get("packer","—")}</div>
                    </div>
                    {status_badge("Packed")}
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
    c1.metric("📦 Packed — Scan Karo", len([s for s in ss.ships if s["status"]=="Packed"]))
    c2.metric("📷 Scanned",           len([s for s in ss.ships if s["status"]=="Scanned"]))
    c3.metric("🚀 Dispatched",        len([s for s in ss.ships if s["status"]=="Dispatched"]))
    po_ids = list({s["poId"] for s in ss.ships if s.get("poId")})
    c4.metric("📋 Active POs",         len(po_ids))

    # PO filter
    sel_po = st.selectbox("📋 Filter by PO", ["ALL"] + po_ids, key="scan_po_filter")
    packed = [s for s in ss.ships if s["status"]=="Packed" and (sel_po=="ALL" or s.get("poId")==sel_po)]
    scanned= [s for s in ss.ships if s["status"]=="Scanned" and (sel_po=="ALL" or s.get("poId")==sel_po)]

    scan_col, log_col = st.columns([3,2])

    with scan_col:
        st.markdown('<div style="background:#111;border-radius:12px;padding:18px;margin-bottom:12px;">', unsafe_allow_html=True)
        st.markdown('<div style="font-size:11px;font-weight:700;color:#0891B2;letter-spacing:2px;text-align:center;margin-bottom:8px;">📷 BARCODE SCAN</div>', unsafe_allow_html=True)
        with st.form("scan_form", clear_on_submit=True):
            scan_val = st.text_input("Scan / type SHP-ID, SKU, Item Code, or UPC",
                                     placeholder="SHP-XXXXX ya barcode...",
                                     key="scan_input")
            if st.form_submit_button("SCAN ➜", use_container_width=True, type="primary"):
                v = scan_val.strip().upper()
                if v:
                    ship = next((s for s in ss.ships
                                 if s["status"]=="Packed"
                                 and (sel_po=="ALL" or s.get("poId")==sel_po)
                                 and (s["id"]==v or s["sku"]==v or s.get("itemCode","")==v or s.get("upc","")==v)), None)
                    if ship:
                        do_status(ship["id"], "Scanned", {"scannedBy": user["name"]})
                        ss.scan_log.insert(0, {"ok":True,"id":v,"msg":f"✅ {ship['product'][:30]} · Qty {ship['qty']}","t":get_ts()})
                        st.success(f"✅ Scanned: {ship['id']}")
                    else:
                        already = next((s for s in ss.ships if s["status"]=="Scanned"
                                        and (s["id"]==v or s["sku"]==v or s.get("itemCode","")==v)), None)
                        msg = f"⚠️ Already scanned — {already['id']}" if already else "❌ Not found or not packed"
                        ss.scan_log.insert(0, {"ok":False,"id":v,"msg":msg,"t":get_ts()})
                        st.error(msg)
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        # Packed items list
        if packed:
            st.markdown('<div class="section-label">📦 Packed — Scan Pending</div>', unsafe_allow_html=True)
            for s in packed:
                c1, c2 = st.columns([4,1])
                with c1:
                    st.markdown(f"""<div class="fc">
                        <div style="font-size:12px;font-weight:600;color:#E7E5E4;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · {s["qty"]} units{f' · UPC: {s["upc"]}' if s.get("upc") else ""}</div>
                    </div>""", unsafe_allow_html=True)
        else:
            st.info("📷 Koi packed item nahi scan ke liye")

    with log_col:
        st.markdown('<div class="section-label">📋 Scan Log</div>', unsafe_allow_html=True)
        if not ss.scan_log:
            st.markdown('<span style="color:#57534E;font-size:12px;">Koi scan nahi hua abhi</span>', unsafe_allow_html=True)
        for entry in ss.scan_log[:30]:
            color = "#86EFAC" if entry["ok"] else "#FCA5A5"
            st.markdown(f"""<div style="padding:6px 0;border-bottom:1px solid #292524;">
                <div style="font-size:11px;font-weight:600;color:{color};">{entry["msg"]}</div>
                <div style="font-size:10px;color:#57534E;">{entry["id"]} · {entry["t"]}</div>
            </div>""", unsafe_allow_html=True)

        if scanned:
            st.markdown('<div class="section-label">✅ Scanned</div>', unsafe_allow_html=True)
            for s in scanned:
                st.markdown(f"""<div style="display:flex;gap:7px;align-items:center;padding:6px 0;border-bottom:1px solid #292524;">
                    <div style="flex:1;min-width:0;">
                        <div style="font-size:11px;font-weight:600;color:#E7E5E4;">{s["product"][:35]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · {s["qty"]} units</div>
                    </div>
                    {status_badge("Scanned")}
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
    c1.metric("📷 Scanned — Add Karo", len(scanned_free))
    c2.metric("📦 Open Cartons",       len([c for c in ss.cartons if not c.get("sealed")]))
    c3.metric("🔒 Sealed",            len([c for c in ss.cartons if c.get("sealed")]))
    c4.metric("📊 Total Units",        sum(c.get("totalQty",0) for c in ss.cartons))

    po_ids = list({s["poId"] for s in ss.ships if s.get("poId")})
    sel_po = st.selectbox("📋 Filter by PO", ["ALL"] + po_ids, key="ctn_po_filter")
    scanned = [s for s in ss.ships if s["status"]=="Scanned" and not s.get("cartonId")
               and (sel_po=="ALL" or s.get("poId")==sel_po)]

    # Active carton info + seal
    active_id = ss.active_carton
    active_c  = next((c for c in ss.cartons if c["id"]==active_id), None) if active_id else None

    if active_c:
        st.markdown(f"""<div style="background:#F59E0B18;border:2px solid #F59E0B55;border-radius:12px;padding:14px 18px;margin-bottom:14px;">
            <div style="font-size:10px;color:#F59E0B;font-weight:700;letter-spacing:1px;">ACTIVE CARTON</div>
            <div style="font-size:22px;font-weight:900;color:#FDE68A;">{active_c["id"]}</div>
            <div style="font-size:12px;color:#78716C;">📍 {active_c["destination"]} · {len(active_c["shipIds"])} items · {active_c["totalQty"]} units</div>
        </div>""", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        if col1.button("🔒 Seal Carton", type="primary"):
            if not active_c["shipIds"]:
                st.error("Carton mein kuch add karo pehle")
            else:
                for i, c in enumerate(ss.cartons):
                    if c["id"] == active_id:
                        ss.cartons[i] = {**c, "sealed":True, "status":"Sealed"}
                        break
                ss.active_carton = None
                st.success(f"🔒 Carton sealed: {active_id}")
                st.rerun()
        if col2.button("✕ Close Active"):
            ss.active_carton = None
            st.rerun()
    else:
        with st.expander("+ Open New Carton"):
            with st.form("open_carton_form"):
                cc1, cc2, cc3 = st.columns(3)
                dest   = cc1.text_input("Destination *", placeholder="BLR IM1 / Pune P3")
                weight = cc2.text_input("Weight", placeholder="15kg")
                po_link= cc3.selectbox("Link PO", ["All / No PO"] + po_ids)
                notes  = st.text_input("Notes", placeholder="Fragile, handle with care...")
                if st.form_submit_button("✅ Open Carton", type="primary"):
                    if not dest:
                        st.error("Destination required")
                    else:
                        new_c = {"id":"CTN-"+gen_id(""),"shipIds":[],"totalQty":0,"totalSKUs":0,
                                 "status":"Open","createdBy":user["name"],"createdOn":today(),
                                 "destination":dest,"weight":weight,"notes":notes,
                                 "poId":po_link,"sealed":False}
                        ss.cartons.insert(0, new_c)
                        ss.active_carton = new_c["id"]
                        st.success(f"📦 Carton opened: {new_c['id']}")
                        st.rerun()

    # Add scanned items to active carton
    if scanned:
        st.markdown('<div class="section-label">📷 Scanned — Carton Mein Add Karo</div>', unsafe_allow_html=True)
        for s in scanned:
            c1, c2 = st.columns([4,1])
            with c1:
                st.markdown(f"""<div class="fc">
                    <div style="font-size:12px;font-weight:600;color:#E7E5E4;">{s["product"][:40]}</div>
                    <div style="font-size:10px;color:#78716C;">{s["id"]} · {s["qty"]} units{f' · PO: {s["poId"]}' if s.get("poId") else ""}</div>
                </div>""", unsafe_allow_html=True)
            with c2:
                btn_active = bool(active_c)
                if st.button("+ Add", key=f"add_ctn_{s['id']}",
                             disabled=not btn_active,
                             use_container_width=True):
                    if active_c["shipIds"] and s["id"] in active_c["shipIds"]:
                        st.error("Already in carton")
                    else:
                        for i, c in enumerate(ss.cartons):
                            if c["id"] == active_id:
                                updated = {**c,
                                           "shipIds": c["shipIds"] + [s["id"]],
                                           "totalQty": c["totalQty"] + s["qty"],
                                           "totalSKUs": c["totalSKUs"] + 1}
                                ss.cartons[i] = updated
                                break
                        for i, ship in enumerate(ss.ships):
                            if ship["id"] == s["id"]:
                                ss.ships[i] = {**ship, "cartonId": active_id}
                                break
                        st.success(f"✅ {s['id']} → {active_id}")
                        st.rerun()
    elif not active_c:
        st.info("📦 Koi scanned item nahi — pehle Barcode Scan karo")

    # All cartons list
    if ss.cartons:
        st.markdown('<div class="section-label">📦 All Master Cartons</div>', unsafe_allow_html=True)
        for c in ss.cartons:
            border_c = "#9333EA" if c.get("sealed") else "#F59E0B"
            ship_tags = " ".join(f'<span style="font-size:10px;background:#292524;padding:2px 8px;border-radius:20px;color:#A8A29E;">{sid}</span>'
                                  for sid in c.get("shipIds",[]))
            col1, col2 = st.columns([4,1])
            with col1:
                st.markdown(f"""<div class="fc" style="border-left:3px solid {border_c};">
                    <div style="display:flex;gap:8px;align-items:center;margin-bottom:4px;">
                        <span style="font-weight:900;font-size:15px;color:#FDE68A;">{c["id"]}</span>
                        {status_badge("Sealed") if c.get("sealed") else '<span class="tag" style="background:#FFFBEB;color:#92400E;">🟡 Open</span>'}
                        {f'<span style="font-size:10px;color:#78716C;">PO: {c["poId"]}</span>' if c.get("poId") and c.get("poId")!="All / No PO" else ""}
                    </div>
                    <div style="font-size:11px;color:#78716C;">📍 {c["destination"]} · {len(c["shipIds"])} ships · {c["totalQty"]} units{f' · {c["weight"]}' if c.get("weight") else ""} · {c["createdBy"]} · {c["createdOn"]}</div>
                    {f'<div style="font-size:10px;color:#A8A29E;margin-top:2px;">📝 {c["notes"]}</div>' if c.get("notes") else ""}
                    <div style="margin-top:8px;">{ship_tags}</div>
                </div>""", unsafe_allow_html=True)
            with col2:
                if not c.get("sealed") and ss.active_carton != c["id"]:
                    if st.button("Resume", key=f"resume_{c['id']}", use_container_width=True):
                        ss.active_carton = c["id"]
                        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  DISPATCH
# ══════════════════════════════════════════════════════════════════════════════
def page_dispatch():
    ships   = st.session_state.ships
    cartons = st.session_state.cartons
    ready   = [s for s in ships if s["status"] in ("Scanned","Packed")]

    st.markdown("### 🚀 Dispatch")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📷 Scanned — Ready", len([s for s in ships if s["status"]=="Scanned"]))
    c2.metric("📦 Packed",         len([s for s in ships if s["status"]=="Packed"]))
    c3.metric("🚀 Dispatched",     len([s for s in ships if s["status"]=="Dispatched"]))
    c4.metric("🔒 Sealed Cartons", len([c for c in cartons if c.get("sealed")]))

    if not ready:
        st.success("🚀 Koi ready shipment nahi!")
    else:
        for s in ready:
            sc_ = SC.get(s["status"],"#888")
            c1, c2 = st.columns([4,1])
            with c1:
                st.markdown(f"""<div class="fc" style="border-left:3px solid {sc_};">
                    <div style="font-weight:700;font-size:13px;color:#FAFAF9;margin-bottom:3px;">{s["product"]}</div>
                    <div style="font-size:11px;color:#78716C;">
                        {s["id"]} &nbsp;·&nbsp; Qty: <b style="color:#FAFAF9">{s["qty"]}</b>
                        {f' &nbsp;·&nbsp; 📍 {s["destination"]}' if s.get("destination") else ""}
                        {f' &nbsp;·&nbsp; 📦 <b style="color:#F59E0B">{s["cartonId"]}</b>' if s.get("cartonId") else ""}
                        {f' &nbsp;·&nbsp; PO: {s["poId"]}' if s.get("poId") else ""}
                    </div>
                </div>""", unsafe_allow_html=True)
            with c2:
                if st.button("🚀 Dispatch", key=f"disp_{s['id']}", use_container_width=True, type="primary"):
                    do_status(s["id"], "Dispatched")
                    st.success(f"🚀 Dispatched: {s['id']}")
                    st.rerun()

    dispatched = [s for s in ships if s["status"]=="Dispatched"]
    if dispatched:
        st.markdown('<div class="section-label">✅ Dispatched</div>', unsafe_allow_html=True)
        for s in dispatched:
            st.markdown(f"""<div class="fc" style="opacity:.7;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:12px;font-weight:600;color:#FAFAF9;">{s["product"][:40]}</div>
                        <div style="font-size:10px;color:#78716C;">{s["id"]} · {s.get("tracking","—")}</div>
                    </div>
                    {status_badge("Dispatched")}
                </div>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  GRN / INBOUND
# ══════════════════════════════════════════════════════════════════════════════
def page_grn():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 📬 GRN / Inbound")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📋 Total GRNs",    len(ss.grns))
    c2.metric("✅ Received",      len([g for g in ss.grns if g["status"]=="Received"]))
    c3.metric("🔄 Partial",       len([g for g in ss.grns if g["status"]=="Partially Received"]))
    c4.metric("🏪 Total SKUs",    len(ss.products))

    tab1, tab2 = st.tabs(["📋 GRN History", "+ New GRN"])

    with tab2:
        with st.form("new_grn_form"):
            st.markdown("**📬 New GRN**")
            r1 = st.columns(4)
            supplier   = r1[0].text_input("Supplier *", placeholder="CPU TECH")
            invoice_no = r1[1].text_input("Invoice No *", placeholder="INV-2024-001")
            platform   = r1[2].selectbox("Platform", PLATFORMS)
            grn_date   = r1[3].text_input("Date", value=today())
            notes      = st.text_input("Notes", placeholder="Condition, remarks...")

            st.markdown("**Items Received**")
            # Use a fixed 5-item form for simplicity
            items_data = []
            for i in range(5):
                cols = st.columns([1.5,2,1,1,1,1])
                sku_g   = cols[0].text_input("SKU", key=f"gs_{i}", placeholder="FED-PC001")
                name_g  = cols[1].text_input("Product", key=f"gn_{i}")
                exp_g   = cols[2].number_input("Expected", key=f"ge_{i}", min_value=0, value=0)
                rec_g   = cols[3].number_input("Received *", key=f"gr_{i}", min_value=0, value=0)
                dmg_g   = cols[4].number_input("Damaged", key=f"gd_{i}", min_value=0, value=0)
                cond_g  = cols[5].selectbox("Condition", COND_OPTS, key=f"gc_{i}")
                if sku_g or name_g:
                    items_data.append({"sku":sku_g,"name":name_g,"expectedQty":int(exp_g),
                                       "receivedQty":int(rec_g),"damaged":int(dmg_g),"condition":cond_g})

            if st.form_submit_button("✅ Submit GRN & Update Stock", type="primary"):
                if not invoice_no or not supplier:
                    st.error("Invoice No aur Supplier required")
                else:
                    items_final = [it for it in items_data if it["receivedQty"] > 0]
                    all_ok = all(it["receivedQty"] >= it["expectedQty"] for it in items_final)
                    grn = {"id":gen_id("GRN-"),"supplier":supplier,"invoiceNo":invoice_no,
                           "platform":platform,"date":grn_date,"notes":notes,
                           "items":items_final,"receivedBy":user["name"],
                           "status":"Received" if all_ok else "Partially Received"}
                    ss.grns.insert(0, grn)
                    # Update inventory
                    for it in items_final:
                        net = it["receivedQty"] - it.get("damaged",0)
                        if net > 0:
                            for j, p in enumerate(ss.products):
                                if p["sku"] == it["sku"] or p["itemCode"] == it["sku"]:
                                    ss.products[j] = {**p, "available": p["available"] + net}
                                    break
                    st.success(f"✅ GRN {grn['id']} created! Inventory updated.")
                    st.rerun()

    with tab1:
        if not ss.grns:
            st.info("📋 Abhi koi GRN nahi")
        for g in ss.grns:
            bc = "#16A34A" if g["status"]=="Received" else "#D97706"
            with st.expander(f"**{g['id']}** — {g['supplier']} · {g['invoiceNo']} · {g['status']}"):
                meta_cols = st.columns(4)
                for j, (lbl, val) in enumerate([("Supplier",g["supplier"]),("Invoice",g["invoiceNo"]),("Date",g["date"]),("Received By",g["receivedBy"])]):
                    meta_cols[j].markdown(f'<div style="background:#292524;border-radius:7px;padding:5px 9px;"><div style="font-size:9px;color:#57534E;font-weight:700;">{lbl.upper()}</div><div style="font-size:11px;font-weight:600;color:#A8A29E;">{val}</div></div>', unsafe_allow_html=True)
                st.markdown("")
                df = pd.DataFrame([{
                    "SKU": it["sku"], "Product": (it.get("name","")[:30]),
                    "Expected": it["expectedQty"], "Received": it["receivedQty"],
                    "Damaged": it.get("damaged",0), "Condition": it["condition"],
                    "Added to Stock": max(0, it["receivedQty"]-it.get("damaged",0))
                } for it in g["items"]])
                st.dataframe(df, use_container_width=True, hide_index=True)
                if g.get("notes"):
                    st.markdown(f'<div style="background:#F59E0B11;border-radius:7px;padding:6px 10px;font-size:11px;color:#FDE68A;">📝 {g["notes"]}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  STOCK VIEW (Purchasing)
# ══════════════════════════════════════════════════════════════════════════════
def page_stock():
    products = st.session_state.products

    st.markdown("### 🛒 Stock View")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("🏪 Total SKUs",    len(products))
    c2.metric("📦 Total Stock",   sum(p["available"] for p in products))
    c3.metric("⚠️ Low Stock",     len([p for p in products if p["available"]-p.get("reserved",0)<50]))
    avg_mrp = sum(p["mrp"] for p in products)/len(products) if products else 0
    c4.metric("💰 Avg MRP",       fmt_inr(avg_mrp))

    df_data = []
    for p in products:
        real = p["available"] - p.get("reserved",0)
        df_data.append({
            "Product":   p["name"][:40],
            "SKU":       p["sku"],
            "Item Code": p.get("itemCode","—"),
            "Category":  p["category"],
            "Available": p["available"],
            "Reserved":  p.get("reserved",0),
            "Free Stock":real,
            "Location":  p.get("location","—"),
            "MRP":       fmt_inr(p["mrp"]),
            "Status":    "⚠️ LOW" if real < 50 else "✅ OK",
        })
    st.dataframe(pd.DataFrame(df_data), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
#  INBOUND POs (Receiver)
# ══════════════════════════════════════════════════════════════════════════════
def page_inbound_pos():
    st.markdown("### 📋 Pending POs (Inbound)")
    open_pos = [p for p in st.session_state.pos if p["status"] != "Completed"]

    if not open_pos:
        st.success("✅ Saare POs process ho gaye!")
        return

    for po in open_pos:
        pc = PLATFORM_COLOR.get(po["platform"],"#888")
        with st.expander(f"**{po['id']}** — {PLATFORM_ICON.get(po['platform'],'')} {po['platform']} · {po['totalQty']} units · {fmt_inr(po['grandTotal'])} · Due {po['expectedDelivery']}"):
            for it in po["items"]:
                st.markdown(f'<span style="font-size:11px;color:#A8A29E;">• {it["name"]} × <b style="color:#FAFAF9">{it["qty"]}</b></span>', unsafe_allow_html=True)
            if st.button("📋 Create GRN", key=f"grn_nav_{po['id']}", type="primary"):
                st.session_state.page = "grn"
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  EMPLOYEES
# ══════════════════════════════════════════════════════════════════════════════
def page_employees():
    ss   = st.session_state
    user = ss.user

    st.markdown("### 👥 Employees")
    c1, c2 = st.columns([3,1])
    c1.markdown(f'<span style="color:#78716C;">{len(ss.employees)} employees</span>', unsafe_allow_html=True)

    with st.expander("+ Add Employee"):
        with st.form("add_emp_form"):
            r1 = st.columns(3)
            name     = r1[0].text_input("Full Name *", placeholder="Raju Kumar")
            username = r1[1].text_input("Username *", placeholder="picker3")
            password = r1[2].text_input("Password *", type="password")
            r2 = st.columns(3)
            role  = r2[0].selectbox("Role", [r for r in ROLES if r != "Admin"])
            phone = r2[1].text_input("Phone", placeholder="9876543210")
            shift = r2[2].selectbox("Shift", ["Morning","Evening","Night"])
            r3 = st.columns(3)
            salary = r3[0].text_input("Salary ₹", placeholder="22000")
            joined = r3[1].text_input("Joining Date", placeholder="2026-01-01")
            status = r3[2].selectbox("Status", ["Active","Inactive","On Leave"])
            if st.form_submit_button("Add Employee", type="primary"):
                if not name or not username:
                    st.error("Name aur Username required")
                else:
                    avatar = "".join(part[0].upper() for part in name.split()[:2])
                    ss.employees.append({
                        "id": len(ss.employees)+1000, "name":name, "username":username,
                        "password":password, "role":role, "avatar":avatar,
                        "phone":phone, "salary":salary, "shift":shift,
                        "joined":joined, "status":status
                    })
                    st.success(f"✅ {name} added!")
                    st.rerun()

    # Table
    for e in ss.employees:
        rc = ROLE_COLOR.get(e["role"],"#888")
        sc_ = "#DCFCE7" if e.get("status","Active")=="Active" else "#FEE2E2"
        st.markdown(f"""<div class="fc">
            <div style="display:flex;align-items:center;gap:12px;">
                <div style="width:32px;height:32px;border-radius:50%;background:{rc}22;border:1.5px solid {rc};
                    display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;color:{rc};flex-shrink:0;">{e["avatar"]}</div>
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
    if   page == "dashboard":  page_dashboard()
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


if __name__ == "__main__" or True:
    main()
