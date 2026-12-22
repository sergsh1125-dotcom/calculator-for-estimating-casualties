import io
import math
import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from fpdf import FPDF
from data import RADII_DATA

# --- БЛОК 1: КОНФІГУРАЦІЯ ТА СТИЛІ ---
st.set_page_config(
    page_title="Прогнозування кількості постраждалих під час наземного ядерного вибуху",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
    .stApp {
        background-color: #0b0e14;
        color: #ffffff;
    }
    .app-title {
        color: #FFD700;
        font-size: 22px;
        font-weight: 800;
        text-transform: uppercase;
        margin-bottom: 20px;
        letter-spacing: 0.5px;
    }
    .sec-header {
        color: #FFD700;
        font-size: 15px;
        font-weight: 700;
        margin-top: 10px;
        margin-bottom: 8px;
    }
    .yellow-divider {
        border-top: 1px solid #334155;
        margin: 12px 0;
    }
    .map-top-bar {
        background-color: #161b22;
        border: 1px solid #FFD700;
        padding: 6px 14px;
        font-size: 13px;
        color: #FFD700;
        font-weight: bold;
        display: flex;
        justify-content: space-between;
        border-radius: 2px 2px 0 0;
    }
    .results-card {
        border: 1px solid #1e293b;
        background-color: #0d1117;
        padding: 18px;
        border-radius: 4px;
        margin-top: 15px;
        line-height: 1.6;
        height: 100%;
    }
    .res-main-title {
        color: #FFD700;
        font-weight: 800;
        font-size: 15px;
        text-transform: uppercase;
        margin-bottom: 12px;
        border-bottom: 1px solid #334155;
        padding-bottom: 6px;
    }
    .res-section-title {
        color: #FFD700;
        font-weight: 700;
        font-size: 13px;
        margin-top: 10px;
        margin-bottom: 4px;
    }
    .res-cat-1 { font-size: 13px; margin-left: 8px; margin-top: 3px; color: #E0E0E0; }
    .res-cat-2 { font-size: 13px; margin-left: 24px; margin-top: 2px; }
    .val-white { color: #FFFFFF !important; font-weight: bold; }
    .color-sev { color: #FF0000 !important; font-weight: bold; }
    .color-mod { color: #FF8C00 !important; font-weight: bold; }
    .color-lit { color: #FFD700 !important; font-weight: bold; }
    .color-tr  { color: #1E90FF !important; font-weight: bold; }
    .color-b   { color: #A52A2A !important; font-weight: bold; }
    .color-r   { color: #FF69B4 !important; font-weight: bold; }
    div.stButton > button:first-child {
        width: 100%;
        font-weight: bold;
        text-transform: uppercase;
        height: 42px;
        border-radius: 3px;
        border: none;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(1) button {
        background-color: #FFD700 !important;
        color: #000000 !important;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) button {
        background-color: #8B0000 !important;
        color: #FFFFFF !important;
    }
    </style>
""", unsafe_allow_html=True)


# --- ДОПОМІЖНІ ФУНКЦІЇ ЕКСПОРТУ (PDF ТА EXCEL) ---
def create_excel_report(params: dict, losses_rows: list, radii_rows: list) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df_params = pd.DataFrame(list(params.items()), columns=["Параметр", "Значення"])
        df_params.to_excel(writer, sheet_name="Вхідні дані", index=False)

        df_losses = pd.DataFrame(losses_rows, columns=["Показник", "Кількість (осіб)"])
        df_losses.to_excel(writer, sheet_name="Втрати населення", index=False)

        df_radii = pd.DataFrame(radii_rows, columns=["Зона ураження", "Радіус (км)", "Площа (кв. км)"])
        df_radii.to_excel(writer, sheet_name="Зони ураження", index=False)

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                col_letter = col[0].column_letter
                ws.column_dimensions[col_letter].width = min(max_len + 4, 65)

    return output.getvalue()


def create_pdf_map_report(lat: float, lon: float, yield_val, density_val: float, zones_to_draw: list) -> bytes:
    fig, ax = plt.subplots(figsize=(7, 7), dpi=150)
    fig.patch.set_facecolor("#0b0e14")
    ax.set_facecolor("#161b22")

    max_r = max(z["radius_km"] for z in zones_to_draw) if zones_to_draw else 1.0

    for z in zones_to_draw:
        r_km = z["radius_km"]
        circle = patches.Circle(
            (0, 0),
            radius=r_km,
            edgecolor=z["color"],
            facecolor=z["color"] if z["fill"] else "none",
            alpha=z["fill_opacity"] if z["fill"] else 1.0,
            linewidth=2.0 if not z["fill"] else 1.2,
            label=f"{z['name']} — {r_km:.2f} км"
        )
        ax.add_patch(circle)

    ax.plot(0, 0, marker="X", color="#FFFFFF", markersize=10, markeredgecolor="#000000", label="Епіцентр")

    limit = max_r * 1.15
    ax.set_xlim(-limit, limit)
    ax.set_ylim(-limit, limit)
    ax.set_aspect("equal")
    ax.grid(True, linestyle="--", alpha=0.3, color="#94a3b8")
    ax.tick_params(colors="#E0E0E0")
    ax.set_xlabel("Відстань, км (Захід ↔ Схід)", color="#FFD700")
    ax.set_ylabel("Відстань, км (Південь ↔ Північ)", color="#FFD700")
    ax.set_title(
        f"Схема зон ураження | Епіцентр: {lat:.4f}, {lon:.4f} | {yield_val}",
        color="#FFD700", fontsize=11, pad=12
    )
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=1,
        fontsize=8,
        facecolor="#0d1117",
        labelcolor="white"
    )

    img_buf = io.BytesIO()
    plt.savefig(img_buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    img_buf.seek(0)

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_fill_color(11, 14, 20)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_text_color(255, 215, 0)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, f"Nuclear Blast Map | Lat: {lat:.4f}, Lon: {lon:.4f}", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(224, 224, 224)
    pdf.cell(0, 7, f"Yield: {yield_val} | Density: {density_val:.1f}k ppl/km2", ln=True, align="C")

    pdf.image(img_buf, x=15, y=32, w=180)
    return bytes(pdf.output())


# --- БЛОК 2: ІНІЦІАЛІЗАЦІЯ СТАНУ (SESSION STATE) ---
if "calculated" not in st.session_state:
    st.session_state.calculated = False
if "epicenter_set" not in st.session_state:
    st.session_state.epicenter_set = False
if "lat" not in st.session_state:
    st.session_state.lat = 50.4501
if "lon" not in st.session_state:
    st.session_state.lon = 30.5234
if "zoom" not in st.session_state:
    st.session_state.zoom = 7
if "coord_version" not in st.session_state:
    st.session_state.coord_version = 0
if "last_click_key" not in st.session_state:
    st.session_state.last_click_key = None
if "auto_recalc_on_click" not in st.session_state:
    st.session_state.auto_recalc_on_click = True
if "base_layer" not in st.session_state:
    st.session_state.base_layer = "OpenStreetMap"

def sync_coords_from_inputs():
    v = st.session_state.coord_version
    st.session_state.lat = float(st.session_state[f"lat_input_{v}"])
    st.session_state.lon = float(st.session_state[f"lon_input_{v}"])
    st.session_state.epicenter_set = True

# --- БЛОК 3: ЛІВА ПАНЕЛЬ (ВХІДНІ ДАНІ) ---
col_left, col_right = st.columns([1.1, 2.0], gap="medium")

with col_left:
    st.markdown('<div class="app-title">Прогнозування кількості постраждалих під час наземного ядерного вибуху</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-header">Вихідні дані</div>', unsafe_allow_html=True)
    yield_val = st.selectbox(
        "Потужність ядерного вибуху (Кт):",
        options=list(RADII_DATA.keys()),
        index=2
    )

    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-header">Координати епіцентру ядерного вибуху</div>', unsafe_allow_html=True)
    st.caption("На старті карта чиста. Клікніть на карті, щоб обрати епіцентр ядерного вибуху або введіть координати вручну.")

    v = st.session_state.coord_version
    col_lat, col_lon = st.columns(2)
    with col_lat:
        lat_val = st.number_input(
            "Широта (Lat):",
            value=float(st.session_state.lat),
            min_value=-90.0,
            max_value=90.0,
            format="%.4f",
            key=f"lat_input_{v}",
            on_change=sync_coords_from_inputs
        )
    with col_lon:
        lon_val = st.number_input(
            "Довгота (Lon):",
            value=float(st.session_state.lon),
            min_value=-180.0,
            max_value=180.0,
            format="%.4f",
            key=f"lon_input_{v}",
            on_change=sync_coords_from_inputs
        )

    st.checkbox(
        "Перераховувати автоматично при кліку на карті",
        key="auto_recalc_on_click"
    )

    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-header">Населення</div>', unsafe_allow_html=True)
    density_val = st.number_input(
        "Щільність населення в зонах руйнування (тис. осіб/кв. км):",
        min_value=0.1,
        max_value=100.0,
        value=4.0,
        step=0.1
    )

    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)

    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        btn_calc = st.button("РОЗРАХУВАТИ")
    with btn_col2:
        btn_clear = st.button("ОЧИСТИТИ")

if btn_clear:
    st.session_state.calculated = False
    st.session_state.epicenter_set = False
    st.session_state.last_click_key = None
    st.rerun()

if btn_calc:
    st.session_state.epicenter_set = True
    st.session_state.calculated = True

# --- БЛОК 4: ПРАВА ПАНЕЛЬ (СТАБІЛЬНА ПІДКЛАДКА + КЛІК + ЗОНИ) ---
with col_right:
    data = RADII_DATA[yield_val]

    r_rad_max = data["radiation"]["degree_1"]
    max_radius = max(
        data["destruction"]["light"],
        data["trauma"]["light"],
        data["burns"]["degree_1"],
        r_rad_max
    )
    max_area = math.pi * (max_radius ** 2)

    if st.session_state.epicenter_set:
        top_bar_left = f"Епіцентр: {lat_val:.4f}, {lon_val:.4f}"
        top_bar_right = f"Радіус: {max_radius:.2f} км | Площа: {max_area:.2f} км²"
    else:
        top_bar_left = "Епіцентр ядерного вибуху не обрано — клікніть на карті"
        top_bar_right = f"Потужність: {yield_val}"

    st.markdown(
        f'''<div class="map-top-bar">
            <span>{top_bar_left}</span>
            <span>{top_bar_right}</span>
        </div>''',
        unsafe_allow_html=True
    )

    st.radio(
        "Підкладка карти:",
        ["OpenStreetMap", "Супутникова карта"],
        horizontal=True,
        key="base_layer"
    )

    MAP_ZONE_STYLES = [
        {"cat": "destruction", "sub": "severe",   "name": "Зона значних руйнувань (44.8 кПа)",                  "color": "#FF0000", "fill": True,  "fill_opacity": 0.40},
        {"cat": "destruction", "sub": "moderate", "name": "Зона помірних руйнувань (10.3 кПа)",                 "color": "#FF8C00", "fill": True,  "fill_opacity": 0.35},
        {"cat": "destruction", "sub": "light",    "name": "Зона слабких руйнувань (3.45 кПа)",                  "color": "#FFD700", "fill": True,  "fill_opacity": 0.25},
        {"cat": "trauma",      "sub": "light",    "name": "Зона травмування (легкі, середні та важкі травми)",  "color": "#1E90FF", "fill": False, "fill_opacity": 0.00},
        {"cat": "burns",       "sub": "degree_1", "name": "Зона опіків (опіки I-ІІІ ступенів)",                 "color": "#A52A2A", "fill": False, "fill_opacity": 0.00},
        {"cat": "radiation",   "sub": "degree_1", "name": "Зона гострої променевої хвороби (ГПХ I-IV ступенів)", "color": "#FF69B4", "fill": False, "fill_opacity": 0.00},
    ]

    m = folium.Map(location=[lat_val, lon_val], zoom_start=st.session_state.zoom, tiles=None)
    m.add_child(folium.LatLngPopup())

    if st.session_state.base_layer == "OpenStreetMap":
        folium.TileLayer("openstreetmap", name="OpenStreetMap").add_to(m)
    else:
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri",
            name="Супутникова карта"
        ).add_to(m)

    zones_to_draw = []
    if st.session_state.epicenter_set:
        for style in MAP_ZONE_STYLES:
            cat, sub = style["cat"], style["sub"]
            if cat in data and sub in data[cat]:
                r_km = data[cat][sub]
                zones_to_draw.append({
                    "name": style["name"],
                    "radius_m": r_km * 1000,
                    "radius_km": r_km,
                    "color": style["color"],
                    "fill": style["fill"],
                    "fill_opacity": style["fill_opacity"]
                })

        zones_to_draw.sort(key=lambda x: x["radius_m"], reverse=True)

        for zone in zones_to_draw:
            folium.Circle(
                location=[lat_val, lon_val],
                radius=zone["radius_m"],
                color=zone["color"],
                fill=zone["fill"],
                fill_color=zone["color"],
                fill_opacity=zone["fill_opacity"],
                weight=2.0 if not zone["fill"] else 1.5
            ).add_to(m)

        folium.Marker(
            [lat_val, lon_val],
            popup=f"<b>Епіцентр вибуху</b><br>{lat_val:.4f}, {lon_val:.4f}",
            icon=folium.Icon(color="black", icon="warning-sign")
        ).add_to(m)

    map_data = st_folium(
        m,
        key="epicenter_map",
        width=None,
        height=440,
        use_container_width=True,
        returned_objects=["last_clicked", "zoom"]
    )

    if map_data:
        if map_data.get("zoom"):
            st.session_state.zoom = map_data["zoom"]

        clicked = map_data.get("last_clicked")
        if clicked and "lat" in clicked and "lng" in clicked:
            new_lat = round(float(clicked["lat"]), 4)
            new_lon = round(float(clicked["lng"]), 4)
            click_key = f"{new_lat:.4f},{new_lon:.4f}"

            should_update = (
                not st.session_state.epicenter_set
                or (
                    click_key != st.session_state.last_click_key
                    and (abs(new_lat - st.session_state.lat) > 1e-6 or abs(new_lon - st.session_state.lon) > 1e-6)
                )
            )

            if should_update:
                st.session_state.last_click_key = click_key
                st.session_state.lat = new_lat
                st.session_state.lon = new_lon
                st.session_state.epicenter_set = True
                st.session_state.coord_version += 1
                if st.session_state.auto_recalc_on_click:
                    st.session_state.calculated = True
                st.rerun()

    # --- БЛОК 5: РОЗРАХУНОК ТА ВИВІД РЕЗУЛЬТАТІВ ---
    if st.session_state.calculated and st.session_state.epicenter_set:
        density_ppl = density_val * 1000

        r_dest_sev = data["destruction"]["severe"]
        r_dest_mod = data["destruction"]["moderate"]
        r_dest_lit = data["destruction"]["light"]

        r_tr_sev = data["trauma"]["severe"]
        r_tr_mod = data["trauma"]["moderate"]
        r_tr_lit = data["trauma"]["light"]

        r_b_3, r_b_2, r_b_1 = data["burns"]["degree_3"], data["burns"]["degree_2"], data["burns"]["degree_1"]
        r_r_4, r_r_3, r_r_2, r_r_1 = data["radiation"]["degree_4"], data["radiation"]["degree_3"], data["radiation"]["degree_2"], data["radiation"]["degree_1"]

        s_dest_sev = math.pi * (r_dest_sev ** 2)
        s_dest_mod = math.pi * max(0.0, (r_dest_mod ** 2) - (r_dest_sev ** 2))
        s_dest_lit = math.pi * max(0.0, (r_dest_lit ** 2) - (r_dest_mod ** 2))

        s_tr_sev = math.pi * (r_tr_sev ** 2)
        s_tr_mod = math.pi * max(0.0, (r_tr_mod ** 2) - (r_tr_sev ** 2))
        s_tr_lit = math.pi * max(0.0, (r_tr_lit ** 2) - (r_tr_mod ** 2))
        s_tr_total = s_tr_sev + s_tr_mod + s_tr_lit

        s_b_3 = math.pi * (r_b_3 ** 2)
        s_b_2 = math.pi * max(0.0, (r_b_2 ** 2) - (r_b_3 ** 2))
        s_b_1_ring = math.pi * max(0.0, (r_b_1 ** 2) - (r_b_2 ** 2))
        s_b_1 = math.pi * (r_b_1 ** 2)

        s_r_4 = math.pi * (r_r_4 ** 2)
        s_r_3 = math.pi * max(0.0, (r_r_3 ** 2) - (r_r_4 ** 2))
        s_r_2 = math.pi * max(0.0, (r_r_2 ** 2) - (r_r_3 ** 2))
        s_r_1_ring = math.pi * max(0.0, (r_r_1 ** 2) - (r_r_2 ** 2))
        s_r_1 = math.pi * (r_r_1 ** 2)

        has_trauma_sev = s_tr_sev * density_ppl
        has_trauma_mod = s_tr_mod * density_ppl
        has_trauma_lit = s_tr_lit * density_ppl
        has_trauma_total = s_tr_total * density_ppl

        has_burns_3 = s_b_3 * density_ppl
        has_burns_2 = s_b_2 * density_ppl
        has_burns_1 = s_b_1_ring * density_ppl
        has_burns_total = s_b_1 * density_ppl

        has_rad_4 = s_r_4 * density_ppl
        has_rad_3 = s_r_3 * density_ppl
        has_rad_2 = s_r_2 * density_ppl
        has_rad_1 = s_r_1_ring * density_ppl
        has_rad_total = s_r_1 * density_ppl

        all_radii = sorted(list(set([
            0.0, r_dest_sev, r_dest_mod, r_dest_lit,
            r_tr_sev, r_tr_mod, r_tr_lit,
            r_b_3, r_b_2, r_b_1,
            r_r_4, r_r_3, r_r_2, r_r_1
        ])))

        pop_all_zones = 0.0
        pop_dest_sev = 0.0
        pop_dest_mod = 0.0
        pop_dest_lit = 0.0
        total_casualties = 0.0

        for i in range(len(all_radii) - 1):
            r_in, r_out = all_radii[i], all_radii[i + 1]
            r_mid = (r_in + r_out) / 2.0

            area = math.pi * (r_out ** 2 - r_in ** 2)
            pop = area * density_ppl

            in_dest_sev = r_mid <= r_dest_sev
            in_dest_mod = (r_mid <= r_dest_mod) and not in_dest_sev
            in_dest_lit = (r_mid <= r_dest_lit) and not (in_dest_sev or in_dest_mod)
            in_any_dest = r_mid <= r_dest_lit

            has_tr = r_mid <= r_tr_lit
            has_b = r_mid <= r_b_1
            has_r = r_mid <= r_r_1

            if in_any_dest or has_tr or has_b or has_r:
                pop_all_zones += pop

            if in_dest_sev:
                pop_dest_sev += pop
            elif in_dest_mod:
                pop_dest_mod += pop
            elif in_dest_lit:
                pop_dest_lit += pop

            if has_tr or has_b or has_r:
                total_casualties += pop

        def fmt_int(val: float) -> str:
            return f"{int(round(val)):,}".replace(",", " ")

        def fmt_float(val: float) -> str:
            return f"{val:.2f}".replace(".", ",")

        res_col1, res_col2 = st.columns(2, gap="medium")

        with res_col1:
            html_losses = f"""<div class="results-card">
<div class="res-main-title">РОЗРАХУНКОВІ ДАНІ ВТРАТ НАСЕЛЕННЯ</div>
<div class="res-section-title">1. Кількість людей, які опинилися у зонах руйнування:</div>
<div class="res-cat-1">• ВСЬОГО: <span class="val-white">{fmt_int(pop_all_zones)} осіб</span></div>
<div class="res-cat-1">• У ТОМУ ЧИСЛІ:</div>
<div class="res-cat-2 color-sev">- зона значних руйнувань: <span class="val-white">{fmt_int(pop_dest_sev)} осіб</span></div>
<div class="res-cat-2 color-mod">- зона помірних руйнувань: <span class="val-white">{fmt_int(pop_dest_mod)} осіб</span></div>
<div class="res-cat-2 color-lit">- зона слабких руйнувань: <span class="val-white">{fmt_int(pop_dest_lit)} осіб</span></div>

<div class="res-section-title">2. Кількість постраждалих:</div>
<div class="res-cat-1">• ВСЬОГО: <span class="val-white">{fmt_int(total_casualties)} осіб</span></div>
<div class="res-cat-1">• У ТОМУ ЧИСЛІ:</div>
<div class="res-cat-2 color-tr">- з травмами (разом легкі, середні та важкі): <span class="val-white">{fmt_int(has_trauma_total)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 40px; color: #E0E0E0;">у тому числі:</div>
<div class="res-cat-2" style="margin-left: 56px;">- легкого ступеню — <span class="val-white">{fmt_int(has_trauma_lit)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- середнього ступеню — <span class="val-white">{fmt_int(has_trauma_mod)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- важкого ступеню — <span class="val-white">{fmt_int(has_trauma_sev)} осіб</span></div>

<div class="res-cat-2 color-b">- з опіками шкіри без захисту (всіх ступенів разом): <span class="val-white">{fmt_int(has_burns_total)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 40px; color: #E0E0E0;">у тому числі:</div>
<div class="res-cat-2" style="margin-left: 56px;">- І ступеня — <span class="val-white">{fmt_int(has_burns_1)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- ІІ ступеня — <span class="val-white">{fmt_int(has_burns_2)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- ІІІ ступеня — <span class="val-white">{fmt_int(has_burns_3)} осіб</span></div>

<div class="res-cat-2 color-r">- з гострою променевою хворобою (всіх ступенів разом): <span class="val-white">{fmt_int(has_rad_total)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 40px; color: #E0E0E0;">у тому числі:</div>
<div class="res-cat-2" style="margin-left: 56px;">- І ступеня — <span class="val-white">{fmt_int(has_rad_1)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- ІІ ступеня — <span class="val-white">{fmt_int(has_rad_2)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- ІІІ ступеня — <span class="val-white">{fmt_int(has_rad_3)} осіб</span></div>
<div class="res-cat-2" style="margin-left: 56px;">- IV ступеня — <span class="val-white">{fmt_int(has_rad_4)} осіб</span></div>
</div>"""
            st.markdown(html_losses, unsafe_allow_html=True)

        with res_col2:
            html_radii = f"""<div class="results-card">
<div class="res-main-title">РАДІУСИ ТА ПЛОЩА ЗОН УРАЖЕННЯ ЯДЕРНОГО ВИБУХУ</div>
<div class="res-section-title">Радіуси та площа зон руйнувань:</div>
<div class="res-cat-1 color-sev">• R зони значних руйнувань (Р=44,8 кПа) (коло червоного кольору) — <span class="val-white">{fmt_float(r_dest_sev)} км</span> (площа — <span class="val-white">{fmt_float(s_dest_sev)} кв.км</span>)</div>
<div class="res-cat-1 color-mod">• R зони помірних руйнувань (Р=10,3 кПа) (кільце помаранчевого кольору) — <span class="val-white">{fmt_float(r_dest_mod)} км</span> (площа кільця — <span class="val-white">{fmt_float(s_dest_mod)} кв.км</span>)</div>
<div class="res-cat-1 color-lit">• R зони слабких руйнувань (Р=3,45 кПа) (кільце жовтого кольору) — <span class="val-white">{fmt_float(r_dest_lit)} км</span> (площа кільця — <span class="val-white">{fmt_float(s_dest_lit)} кв.км</span>)</div>

<div class="res-section-title">Радіуси та площа зони травмування від дії ударної хвилі та надмірного тиску (коло з окружністю синього кольору):</div>
<div class="res-cat-1 color-tr">• R зони травмування (легке) (Р=20 кПа) — <span class="val-white">{fmt_float(r_tr_lit)} км</span> (площа кільця — <span class="val-white">{fmt_float(s_tr_lit)} кв.км</span>)</div>
<div class="res-cat-1 color-tr">• R зони травмування (середнє) (Р=50 кПа) — <span class="val-white">{fmt_float(r_tr_mod)} км</span> (площа кільця — <span class="val-white">{fmt_float(s_tr_mod)} кв.км</span>)</div>
<div class="res-cat-1 color-tr">• R зони травмування (важке) (Р=100 кПа) — <span class="val-white">{fmt_float(r_tr_sev)} км</span> (площа кола — <span class="val-white">{fmt_float(s_tr_sev)} кв.км</span>)</div>

<div class="res-section-title">Радіуси та площа зон ураження від світлового та іонізуючого випромінювання:</div>
<div class="res-cat-1 color-b">• R зони опіків шкіри без захисту (I-ІІІ ступенів) (коло з окружністю коричневого кольору) — <span class="val-white">{fmt_float(r_b_1)} км</span> (площа — <span class="val-white">{fmt_float(s_b_1)} кв.км</span>)</div>
<div class="res-cat-1 color-r">• R зони гострої променевої хвороби (І-ІV ступенів) (коло з окружністю рожевого кольору) — <span class="val-white">{fmt_float(r_r_1)} км</span> (площа — <span class="val-white">{fmt_float(s_r_1)} кв.км</span>)</div>
</div>"""
            st.markdown(html_radii, unsafe_allow_html=True)

        # --- БЛОК 6: ТАБЛИЧНИЙ ПЕРЕГЛЯД ТА ЕКСПОРТ (PDF / EXCEL) ---
        st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-header">Табличне представлення та експорт звіту</div>', unsafe_allow_html=True)

        params_dict = {
            "Потужність вибуху": yield_val,
            "Широта (Lat)": f"{lat_val:.4f}",
            "Довгота (Lon)": f"{lon_val:.4f}",
            "Щільність населення (тис. осіб/кв. км)": density_val,
        }

        losses_rows = [
            ("Всього у зонах руйнування", int(round(pop_all_zones))),
            ("Зона значних руйнувань", int(round(pop_dest_sev))),
            ("Зона помірних руйнувань", int(round(pop_dest_mod))),
            ("Зона слабких руйнувань", int(round(pop_dest_lit))),
            ("Всього постраждалих", int(round(total_casualties))),
            ("З травмами (всього)", int(round(has_trauma_total))),
            (" - легкого ступеню", int(round(has_trauma_lit))),
            (" - середнього ступеню", int(round(has_trauma_mod))),
            (" - важкого ступеню", int(round(has_trauma_sev))),
            ("З опіками шкіри (всього)", int(round(has_burns_total))),
            (" - І ступеня", int(round(has_burns_1))),
            (" - ІІ ступеня", int(round(has_burns_2))),
            (" - ІІІ ступеня", int(round(has_burns_3))),
            ("З гострою променевою хворобою (всього)", int(round(has_rad_total))),
            (" - І ступеня", int(round(has_rad_1))),
            (" - ІІ ступеня", int(round(has_rad_2))),
            (" - ІІІ ступеня", int(round(has_rad_3))),
            (" - IV ступеня", int(round(has_rad_4))),
        ]

        radii_rows = [
            ("Зона значних руйнувань (44,8 кПа)", round(r_dest_sev, 2), round(s_dest_sev, 2)),
            ("Зона помірних руйнувань (10,3 кПа)", round(r_dest_mod, 2), round(s_dest_mod, 2)),
            ("Зона слабких руйнувань (3,45 кПа)", round(r_dest_lit, 2), round(s_dest_lit, 2)),
            ("Травмування легке (20 кПа)", round(r_tr_lit, 2), round(s_tr_lit, 2)),
            ("Травмування середнє (50 кПа)", round(r_tr_mod, 2), round(s_tr_mod, 2)),
            ("Травмування важке (100 кПа)", round(r_tr_sev, 2), round(s_tr_sev, 2)),
            ("Опіки шкіри (І-ІІІ ступенів)", round(r_b_1, 2), round(s_b_1, 2)),
            ("Гостра променева хвороба (І-IV ступенів)", round(r_r_1, 2), round(s_r_1, 2)),
        ]

        df_summary = pd.DataFrame(losses_rows, columns=["Показник", "Кількість (осіб)"])
        st.dataframe(df_summary, use_container_width=True, hide_index=True)

        dl_col1, dl_col2 = st.columns(2, gap="medium")
        with dl_col1:
            st.download_button(
                label="ЗБЕРЕГТИ КАРТУ (PDF)",
                data=create_pdf_map_report(lat_val, lon_val, yield_val, density_val, zones_to_draw),
                file_name=f"blast_map_{lat_val:.4f}_{lon_val:.4f}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        with dl_col2:
            st.download_button(
                label="ЗБЕРЕГТИ РОЗРАХУНКИ (EXCEL)",
                data=create_excel_report(params_dict, losses_rows, radii_rows),
                file_name=f"blast_report_{lat_val:.4f}_{lon_val:.4f}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
