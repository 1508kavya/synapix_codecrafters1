import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime
import json
import os
import uuid

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CivicWatch – Nellore",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Syne', sans-serif !important;
}

[data-testid="stAppViewContainer"] {
    background: #0d1117;
    color: #e6edf3;
}

[data-testid="stSidebar"] {
    background: #161b22 !important;
    border-right: 1px solid #30363d;
}

.metric-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: #58a6ff; }
.metric-card .number {
    font-family: 'Syne', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    line-height: 1;
}
.metric-card .label {
    font-size: 0.78rem;
    color: #8b949e;
    margin-top: 6px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.report-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-left: 4px solid;
    border-radius: 8px;
    padding: 14px 18px;
    margin-bottom: 10px;
}

.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.stButton > button {
    background: #238636;
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Syne', sans-serif;
    font-weight: 600;
    padding: 0.5rem 1.5rem;
    width: 100%;
    transition: background 0.2s;
}
.stButton > button:hover { background: #2ea043; }

div[data-testid="stSelectbox"] label,
div[data-testid="stTextInput"] label,
div[data-testid="stTextArea"] label,
div[data-testid="stSlider"] label {
    color: #8b949e !important;
    font-size: 0.82rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

section[data-testid="stSidebar"] .stSelectbox label {
    color: #8b949e !important;
}

.page-title {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #e6edf3;
    margin-bottom: 0;
}
.page-sub {
    color: #8b949e;
    font-size: 0.9rem;
    margin-top: 2px;
    margin-bottom: 1.5rem;
}

hr { border-color: #30363d; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
DATA_FILE = "reports.json"
# switched from Vijayawada to Nellore (Andhra Pradesh) center coordinates
CITY_CENTER = [14.4426, 79.9865]  # Nellore lat/lon
# original constant name kept for backward compatibility references
VIJAYAWADA = CITY_CENTER

CATEGORIES = {
    "Road / Infrastructure": {"color": "#f78166", "icon": "🛣️", "marker": "red"},
    "Power / Water Outage":  {"color": "#ffa657", "icon": "⚡", "marker": "orange"},
    "Garbage / Sanitation":  {"color": "#7ee787", "icon": "🗑️", "marker": "green"},
    "Crime / Safety":        {"color": "#a5d6ff", "icon": "🚨", "marker": "blue"},
}

STATUSES = {
    "Open":        {"color": "#f78166", "bg": "#3d1a1a"},
    "In Progress": {"color": "#ffa657", "bg": "#3d2a0a"},
    "Resolved":    {"color": "#7ee787", "bg": "#0d3321"},
}

AREAS = [
    "Benz Circle", "Governorpet", "Patamata", "Siddhartha Nagar",
    "Moghalrajpuram", "Suryaraopet", "Labbipet", "MG Road",
    "Kanuru", "Gunadala", "Alankar Theatre Area", "Other"
]

# ── Data helpers ──────────────────────────────────────────────────────────────
def load_reports():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            data = json.load(f)
        # if the stored reports are far from the current CITY_CENTER (e.g. the app was
        # repurposed for a new city), move them to the center so they remain visible.
        for r in data:
            if abs(r.get("lat", 0) - CITY_CENTER[0]) > 1 or abs(r.get("lon", 0) - CITY_CENTER[1]) > 1:
                r["lat"], r["lon"] = CITY_CENTER
        return data
    # Seed with demo data
    demo = [
        {"id": str(uuid.uuid4()), "title": "Large pothole near bus stop", "category": "Road / Infrastructure",
         "area": "Benz Circle", "description": "Deep pothole causing accidents near the main bus stop.",
         "lat": 14.4510, "lon": 79.9860, "status": "Open", "upvotes": 14,
         "timestamp": "2024-02-10 09:15", "reporter": "Anonymous"},
        {"id": str(uuid.uuid4()), "title": "Street lights not working", "category": "Power / Water Outage",
         "area": "Governorpet", "description": "3 consecutive street lights out for 5 days.",
         "lat": 14.4450, "lon": 79.9900, "status": "In Progress", "upvotes": 8,
         "timestamp": "2024-02-12 18:30", "reporter": "Ravi K."},
        {"id": str(uuid.uuid4()), "title": "Garbage not collected for a week", "category": "Garbage / Sanitation",
         "area": "Patamata", "description": "Overflowing bins causing health hazard near the school.",
         "lat": 14.4400, "lon": 79.9840, "status": "Open", "upvotes": 22,
         "timestamp": "2024-02-14 07:00", "reporter": "Sunita M."},
        {"id": str(uuid.uuid4()), "title": "Chain snatching incidents", "category": "Crime / Safety",
         "area": "MG Road", "description": "Multiple chain snatching reports near evening market.",
         "lat": 14.4470, "lon": 79.9920, "status": "Open", "upvotes": 31,
         "timestamp": "2024-02-15 20:45", "reporter": "Anonymous"},
        {"id": str(uuid.uuid4()), "title": "Water pipeline burst", "category": "Power / Water Outage",
         "area": "Labbipet", "description": "Main water pipeline burst flooding the road.",
         "lat": 14.4430, "lon": 79.9870, "status": "Resolved", "upvotes": 19,
         "timestamp": "2024-02-08 11:00", "reporter": "Prasad V."},
        {"id": str(uuid.uuid4()), "title": "Open drain overflow", "category": "Garbage / Sanitation",
         "area": "Kanuru", "description": "Drain overflowing into residential area after rain.",
         "lat": 14.4390, "lon": 79.9910, "status": "In Progress", "upvotes": 11,
         "timestamp": "2024-02-16 14:20", "reporter": "Anonymous"},
    ]
    save_reports(demo)
    return demo

def save_reports(reports):
    with open(DATA_FILE, "w") as f:
        json.dump(reports, f, indent=2)

def get_df(reports):
    return pd.DataFrame(reports) if reports else pd.DataFrame()

# ── Session state ─────────────────────────────────────────────────────────────
if "reports" not in st.session_state:
    st.session_state.reports = load_reports()
if "upvoted" not in st.session_state:
    st.session_state.upvoted = set()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏙️ CivicWatch")
    st.markdown("<p style='color:#8b949e;font-size:0.8rem;margin-top:-8px'>Nellore, Andhra Pradesh</p>", unsafe_allow_html=True)
    st.markdown("---")

    page = st.radio("Navigate", ["🗺️ Live Map", "📝 Report a Problem", "📋 All Reports", "📊 Analytics"], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**Filter by Category**")
    sel_cats = []
    for cat, meta in CATEGORIES.items():
        if st.checkbox(f"{meta['icon']} {cat}", value=True, key=f"cat_{cat}"):
            sel_cats.append(cat)

    st.markdown("**Filter by Status**")
    sel_status = []
    for s in STATUSES:
        if st.checkbox(s, value=True, key=f"st_{s}"):
            sel_status.append(s)

# ── Filtered data ─────────────────────────────────────────────────────────────
all_reports = st.session_state.reports
# if user deselects everything, fall back to showing all categories/statuses
if not sel_cats:
    sel_cats = list(CATEGORIES.keys())
if not sel_status:
    sel_status = list(STATUSES.keys())
filtered = [r for r in all_reports if r["category"] in sel_cats and r["status"] in sel_status]
df = get_df(filtered)
df_all = get_df(all_reports)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: LIVE MAP
# ═══════════════════════════════════════════════════════════════════════════════
if page == "🗺️ Live Map":
    st.markdown('<p class="page-title">Live Community Map</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="page-sub">Showing {len(filtered)} reports · Click a marker for details</p>', unsafe_allow_html=True)

    # Metric row
    cols = st.columns(4)
    totals = {cat: sum(1 for r in all_reports if r["category"] == cat) for cat in CATEGORIES}
    for i, (cat, meta) in enumerate(CATEGORIES.items()):
        with cols[i]:
            st.markdown(f"""
            <div class="metric-card">
                <div class="number" style="color:{meta['color']}">{totals[cat]}</div>
                <div class="label">{meta['icon']} {cat.split('/')[0].strip()}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Map
    m = folium.Map(location=CITY_CENTER, zoom_start=13, tiles="CartoDB dark_matter")

    for r in filtered:
        cat_meta = CATEGORIES[r["category"]]
        status_color = STATUSES[r["status"]]["color"]
        popup_html = f"""
        <div style="font-family:sans-serif;min-width:200px">
            <b style="font-size:14px">{r['title']}</b><br>
            <span style="color:{cat_meta['color']}">{cat_meta['icon']} {r['category']}</span><br>
            <span style="color:#888">📍 {r['area']}</span><br>
            <span style="color:{status_color}">● {r['status']}</span><br>
            <hr style="margin:6px 0">
            <span style="font-size:12px;color:#555">{r['description']}</span><br>
            <small style="color:#888">👍 {r['upvotes']} upvotes · {r['timestamp']}</small>
        </div>"""
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=10,
            color=cat_meta["color"],
            fill=True,
            fill_color=cat_meta["color"],
            fill_opacity=0.8,
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=f"{cat_meta['icon']} {r['title']} — {r['area']}",
        ).add_to(m)

    st_folium(m, width="100%", height=520, returned_objects=[])

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: REPORT A PROBLEM
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📝 Report a Problem":
    st.markdown('<p class="page-title">Report a Problem</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-sub">Help your community by flagging issues in Nellore</p>', unsafe_allow_html=True)

    col1, col2 = st.columns([1.2, 1])

    with col1:
        with st.form("report_form", clear_on_submit=True):
            title = st.text_input("Problem Title *", placeholder="e.g. Pothole on Main Road")
            category = st.selectbox("Category *", list(CATEGORIES.keys()))
            area = st.selectbox("Area / Locality *", AREAS)
            description = st.text_area("Description", placeholder="Describe the problem in detail...", height=120)
            reporter = st.text_input("Your Name (optional)", placeholder="Anonymous")

            st.markdown("**Pin Location on Map** — drag the marker to the exact spot")
            loc_map = folium.Map(location=CITY_CENTER, zoom_start=13, tiles="CartoDB dark_matter")
            folium.Marker(CITY_CENTER, draggable=True, tooltip="Drag me to problem location").add_to(loc_map)
            map_data = st_folium(loc_map, width="100%", height=300, key="report_map")

            submitted = st.form_submit_button("🚨 Submit Report")

        if submitted:
            if not title or not category or not area:
                st.error("Please fill in all required fields.")
            else:
                lat = CITY_CENTER[0]
                lon = CITY_CENTER[1]
                if map_data and map_data.get("last_clicked"):
                    lat = map_data["last_clicked"]["lat"]
                    lon = map_data["last_clicked"]["lng"]

                new_report = {
                    "id": str(uuid.uuid4()),
                    "title": title,
                    "category": category,
                    "area": area,
                    "description": description,
                    "lat": lat,
                    "lon": lon,
                    "status": "Open",
                    "upvotes": 0,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "reporter": reporter if reporter else "Anonymous",
                }
                st.session_state.reports.append(new_report)
                save_reports(st.session_state.reports)
                st.success(f"✅ Report submitted! Thank you, {new_report['reporter']}.")

    with col2:
        st.markdown("#### 📌 Submission Tips")
        st.info("• Be specific about the location\n• Add a clear, descriptive title\n• Click the map to pin the exact spot\n• More detail = faster resolution")

        st.markdown("#### 📊 Category Guide")
        for cat, meta in CATEGORIES.items():
            st.markdown(f"**{meta['icon']} {cat}**")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: ALL REPORTS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📋 All Reports":
    st.markdown('<p class="page-title">All Reports</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="page-sub">{len(filtered)} reports matching current filters</p>', unsafe_allow_html=True)

    sort_by = st.selectbox("Sort by", ["Newest", "Most Upvoted", "Status"])
    reports_sorted = list(filtered)
    if sort_by == "Newest":
        reports_sorted.sort(key=lambda r: r["timestamp"], reverse=True)
    elif sort_by == "Most Upvoted":
        reports_sorted.sort(key=lambda r: r["upvotes"], reverse=True)
    elif sort_by == "Status":
        order = {"Open": 0, "In Progress": 1, "Resolved": 2}
        reports_sorted.sort(key=lambda r: order.get(r["status"], 9))

    for r in reports_sorted:
        cat_meta = CATEGORIES[r["category"]]
        st_meta = STATUSES[r["status"]]
        st.markdown(f"""
        <div class="report-card" style="border-left-color:{cat_meta['color']}">
            <div style="display:flex;justify-content:space-between;align-items:flex-start">
                <div>
                    <span style="font-family:'Syne',sans-serif;font-weight:700;font-size:1rem">{r['title']}</span>
                    &nbsp;<span class="badge" style="background:{st_meta['bg']};color:{st_meta['color']}">{r['status']}</span>
                </div>
                <span style="color:#8b949e;font-size:0.78rem">{r['timestamp']}</span>
            </div>
            <div style="margin-top:4px;color:#8b949e;font-size:0.82rem">
                {cat_meta['icon']} {r['category']} &nbsp;·&nbsp; 📍 {r['area']} &nbsp;·&nbsp; 👤 {r['reporter']}
            </div>
            <div style="margin-top:6px;font-size:0.88rem;color:#c9d1d9">{r['description']}</div>
            <div style="margin-top:8px;font-size:0.8rem;color:#8b949e">👍 {r['upvotes']} upvotes</div>
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b, col_c = st.columns([1, 1, 6])
        with col_a:
            if st.button("👍 Upvote", key=f"up_{r['id']}"):
                if r["id"] not in st.session_state.upvoted:
                    for rep in st.session_state.reports:
                        if rep["id"] == r["id"]:
                            rep["upvotes"] += 1
                    st.session_state.upvoted.add(r["id"])
                    save_reports(st.session_state.reports)
                    st.rerun()
        with col_b:
            new_status = st.selectbox("", list(STATUSES.keys()),
                                       index=list(STATUSES.keys()).index(r["status"]),
                                       key=f"status_{r['id']}", label_visibility="collapsed")
            if new_status != r["status"]:
                for rep in st.session_state.reports:
                    if rep["id"] == r["id"]:
                        rep["status"] = new_status
                save_reports(st.session_state.reports)
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Analytics":
    import plotly.express as px
    import plotly.graph_objects as go

    st.markdown('<p class="page-title">Analytics</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-sub">Insights across all community reports</p>', unsafe_allow_html=True)

    if df_all.empty:
        st.warning("No data yet.")
    else:
        col1, col2 = st.columns(2)

        with col1:
            cat_counts = df_all["category"].value_counts().reset_index()
            cat_counts.columns = ["Category", "Count"]
            colors = [CATEGORIES[c]["color"] for c in cat_counts["Category"]]
            fig = px.bar(cat_counts, x="Count", y="Category", orientation="h",
                         title="Reports by Category",
                         color="Category",
                         color_discrete_sequence=colors)
            fig.update_layout(paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
                              font_color="#e6edf3", showlegend=False,
                              title_font_family="Syne")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            status_counts = df_all["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            s_colors = [STATUSES[s]["color"] for s in status_counts["Status"]]
            fig2 = px.pie(status_counts, names="Status", values="Count",
                          title="Status Breakdown",
                          color="Status",
                          color_discrete_sequence=s_colors,
                          hole=0.4)
            fig2.update_layout(paper_bgcolor="#161b22", font_color="#e6edf3",
                               title_font_family="Syne")
            st.plotly_chart(fig2, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            area_counts = df_all["area"].value_counts().head(8).reset_index()
            area_counts.columns = ["Area", "Count"]
            fig3 = px.bar(area_counts, x="Area", y="Count",
                          title="Top 8 Problem Areas",
                          color="Count", color_continuous_scale="Reds")
            fig3.update_layout(paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
                               font_color="#e6edf3", title_font_family="Syne",
                               xaxis_tickangle=-30)
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            upvote_df = df_all.nlargest(8, "upvotes")[["title", "upvotes", "category"]]
            upvote_df["title"] = upvote_df["title"].str[:30] + "..."
            colors2 = [CATEGORIES[c]["color"] for c in upvote_df["category"]]
            fig4 = px.bar(upvote_df, x="upvotes", y="title", orientation="h",
                          title="Most Upvoted Reports",
                          color="category",
                          color_discrete_map={c: CATEGORIES[c]["color"] for c in CATEGORIES})
            fig4.update_layout(paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
                               font_color="#e6edf3", showlegend=False,
                               title_font_family="Syne")
            st.plotly_chart(fig4, use_container_width=True)
