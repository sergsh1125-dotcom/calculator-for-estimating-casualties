import csv
import io
import math
import streamlit as st
import streamlit.components.v1 as components
import folium
from streamlit_folium import st_folium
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
    .map-a4-marker { display: none; }
    .map-a4-marker + div[data-testid="stCustomComponentV1"] {
        width: 100%;
        aspect-ratio: 297 / 210;
        max-height: 620px;
        overflow: hidden;
        border: 1px solid #FFD700;
        border-top: none;
        border-radius: 0;
        background-color: #161b22;
    }
    .map-a4-marker + div[data-testid="stCustomComponentV1"] > div,
    .map-a4-marker + div[data-testid="stCustomComponentV1"] iframe {
        width: 100% !important;
        height: 100% !important;
        min-height: 100% !important;
    }
    .map-legend {
        background-color: #161b22;
        border: 1px solid #FFD700;
        border-top: none;
        padding: 8px 12px;
        border-radius: 0 0 2px 2px;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 6px 16px;
        font-size: 12px;
        color: #E0E0E0;
    }
    .map-legend-item {
        display: flex;
        align-items: center;
        gap: 8px;
        line-height: 1.3;
    }
    .map-legend-swatch {
        width: 14px;
        height: 14px;
        border-radius: 2px;
        flex-shrink: 0;
        border: 1.5px solid #ffffff;
        box-sizing: border-box;
    }
    .map-legend-ring {
        background: transparent !important;
        border-width: 2.5px !important;
    }
    .results-card {
        border: 1px solid #1e293b;
        background-color: #0d1117;
        padding: 18px;
        border-radius: 4px;
        margin-top: 15px;
        line-height: 1.6;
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

    .action-buttons-marker { display: none; }
    .action-buttons-marker + div[data-testid="stHorizontalBlock"] button {
        width: 100%;
        font-weight: bold;
        text-transform: uppercase;
        height: 42px;
        border-radius: 3px;
        border: none;
    }
    .action-buttons-marker + div[data-testid="stHorizontalBlock"] > div:nth-child(1) button {
        background-color: #FFD700 !important;
        color: #000000 !important;
    }
    .action-buttons-marker + div[data-testid="stHorizontalBlock"] > div:nth-child(2) button {
        background-color: #8B0000 !important;
        color: #FFFFFF !important;
    }

    .export-buttons-marker { display: none; }
    .export-buttons-marker + div[data-testid="stHorizontalBlock"] button {
        width: 100%;
        font-weight: bold;
        text-transform: uppercase;
        height: 42px;
        border-radius: 3px;
        border: 1px solid #FFD700;
        background-color: #161b22 !important;
        color: #FFD700 !important;
    }

    @page {
        size: A4 landscape;
        margin: 8mm;
    }

    @media print {
        [data-testid="stSidebar"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        [data-testid="stHorizontalBlock"] > div:nth-child(1),
        .stRadio,
        .stCheckbox,
        .stButton,
        .stDownloadButton,
        .results-card,
        .sec-header,
        .yellow-divider,
        iframe[title="streamlit.components.v1.html"] {
            display: none !important;
        }

        html, body, .stApp, [data-testid="stMain"], .block-container {
            width: 281mm !important;
            max-width: 281mm !important;
            margin: 0 !important;
            padding: 0 !important;
            background-color: #ffffff !important;
            color: #000000 !important;
        }

        [data-testid="stHorizontalBlock"],
        [data-testid="stHorizontalBlock"] > div:nth-child(2),
        [data-testid="stVerticalBlock"],
        [data-testid="element-container"] {
            width: 100% !important;
            max-width: 100% !important;
            flex: 1 1 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            gap: 0 !important;
        }

        .map-top-bar {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 1.5px solid #000000 !important;
            border-bottom: none !important;
            height: 10mm !important;
            align-items: center;
            box-sizing: border-box;
            break-inside: avoid;
            page-break-inside: avoid;
        }

        .map-a4-marker + div[data-testid="stCustomComponentV1"],
        [data-testid="stCustomComponentV1"] {
            width: 281mm !important;
            height: 164mm !important;
            min-height: 164mm !important;
            max-height: 164mm !important;
            aspect-ratio: auto !important;
            border: 1.5px solid #000000 !important;
            border-top: none !important;
            border-radius: 0 !important;
            break-inside: avoid;
            page-break-inside: avoid;
        }

        .map-a4-marker + div[data-testid="stCustomComponentV1"] > div,
        .map-a4-marker + div[data-testid="stCustomComponentV1"] iframe,
        iframe[title="streamlit_folium.st_folium"] {
            width: 100% !important;
            height: 164mm !important;
            min-height: 164mm !important;
            max-height: 164mm !important;
        }

        .map-legend {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 1.5px solid #000000 !important;
            border-radius: 0 !important;
            grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
            font-size: 9.5pt !important;
            padding: 5px 10px !important;
            break-inside: avoid;
            page-break-inside: avoid;
        }
        .map-legend-swatch {
            border-color: #000000 !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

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

    st.markdown('<div class="sec-header">Щільність населення по зонах руйнування (тис. осіб/кв. км)</div>', unsafe_allow_html=True)
    density_sev = st.number_input(
        "Зона значних руйнувань (44,8 кПа):",
        min_value=0.0,
        max_value=100.0,
        value=4.0,
        step=0.1
    )
    density_mod = st.number_input(
        "Зона помірних руйнувань (10,3 кПа):",
        min_value=0.0,
        max_value=100.0,
        value=4.0,
        step=0.1
    )
    density_lit = st.number_input(
        "Зона слабких руйнувань (3,45 кПа):",
        min_value=0.0,
        max_value=100.0,
        value=4.0,
        step=0.1
    )
    density_ext = st.number_input(
        "Поза зоною слабких руйнувань (за потреби):",
        min_value=0.0,
        max_value=100.0,
        value=0.1,
        step=0.1
    )

    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)

    st.markdown('<div class="action-buttons-marker"></div>', unsafe_allow_html=True)
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        btn_calc = st.button("РОЗРАХУВАТИ", key="btn_calc_main")
    with btn_col2:
        btn_clear = st.button("ОЧИСТИТИ", key="btn_clear_main")

if btn_clear:
    st.session_state.calculated = False
    st.session_state.epicenter_set = False
    st.session_state.last_click_key = None
    st.rerun()

if btn_calc:
    st.session_state.epicenter_set = True
    st.session_state.calculated = True

# --- БЛОК 4: ПРАВА ПАНЕЛЬ (СТАБІЛЬНА ПІДКЛАДКА + КЛІК + ЗОНИ + ЛЕГЕНДА) ---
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
        top_bar_left = f"Епіцентр: {lat_val:.4f}, {lon_val:.4f} | А4 альбомний"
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

    st.markdown('<div class="map-a4-marker"></div>', unsafe_allow_html=True)
    map_data = st_folium(
        m,
        key="epicenter_map",
        width=None,
        height=540,
        use_container_width=True,
        returned_objects=["last_clicked", "zoom"]
    )

    legend_entries = [
        ("Зона значних руйнувань (44,8 кПа)", "#FF0000", True, f"{data['destruction']['severe']:.2f} км"),
        ("Зона помірних руйнувань (10,3 кПа)", "#FF8C00", True, f"{data['destruction']['moderate']:.2f} км"),
        ("Зона слабких руйнувань (3,45 кПа)", "#FFD700", True, f"{data['destruction']['light']:.2f} км"),
        ("Зона травмування (легке, Р=20 кПа)", "#1E90FF", False, f"{data['trauma']['light']:.2f} км"),
        ("Зона опіків шкіри (I–III ст.)", "#A52A2A", False, f"{data['burns']['degree_1']:.2f} км"),
        ("Зона ГПХ (I–IV ст.)", "#FF69B4", False, f"{data['radiation']['degree_1']:.2f} км"),
    ]

    legend_items_html = []
    for label, color, is_fill, r_txt in legend_entries:
        swatch_cls = "map-legend-swatch" if is_fill else "map-legend-swatch map-legend-ring"
        swatch_style = (
            f"background-color: {color}; border-color: {color};"
            if is_fill
            else f"border-color: {color};"
        )
        radius_part = f" — <b>{r_txt}</b>" if st.session_state.epicenter_set else ""
        legend_items_html.append(
            f'<div class="map-legend-item">'
            f'<span class="{swatch_cls}" style="{swatch_style}"></span>'
            f'<span>{label}{radius_part}</span>'
            f'</div>'
        )

    st.markdown(
        f'<div class="map-legend">{"".join(legend_items_html)}</div>',
        unsafe_allow_html=True
    )

    if map_data:
        if map_data.get("zoom"):
            st.session_state.zoom = map_data["zoom"]

        clicked = map_data.get("last_clicked")
        if clicked and "lat" in clicked and "lng" in clicked:
            new_lat = round(float(clicked["lat"]), 4)
            new_lon = round(float(clicked["lng"]), 4)
            click_key = f"{new_lat:.4f},{new_lon:.4f}"
