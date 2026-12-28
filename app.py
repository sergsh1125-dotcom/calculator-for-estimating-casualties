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
    .map-legend {
        background-color: #161b22;
        border: 1px solid #FFD700;
        border-top: none;
        padding: 8px 12px;
        border-radius: 0 0 2px 2px;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        grid-template-rows: repeat(3, auto);
        grid-auto-flow: column;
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
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            grid-template-rows: repeat(3, auto) !important;
            grid-auto-flow: column !important;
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
    if st.session_state.auto_recalc_on_click:
        st.session_state.calculated = True

# --- БЛОК 3: ЛІВА ПАНЕЛЬ (ВХІДНІ ДАНІ) ---
col_left, col_right = st.columns([1.1, 2.0], gap="medium")

with col_left:
    st.markdown('<div class="app-title">Прогнозування кількості постраждалих під час наземного ядерного вибуху</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-header">Вихідні дані</div>', unsafe_allow_html=True)
    yield_val = st.selectbox(
        "Потужність ядерного вибуху (Кт):",
        options=list(RADII_DATA.keys()),
        index=min(2, max(0, len(RADII_DATA) - 1))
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
    st.session_state.coord_version += 1
    st.rerun()

if btn_calc:
    st.session_state.epicenter_set = True
    st.session_state.calculated = True
    st.rerun()

# --- БЛОК 4: ПРАВА ПАНЕЛЬ (СТАБІЛЬНА ПІДКЛАДКА + КЛІК + ЗОНИ + ЛЕГЕНДА) ---
with col_right:
    data = RADII_DATA[yield_val]
    dest_data = data.get("destruction", {})
    trauma_data = data.get("trauma", {})
    burns_data = data.get("burns", {})
    rad_data = data.get("radiation", {})

    r_dest_sev = float(dest_data.get("severe", 0.0))
    r_dest_mod = float(dest_data.get("moderate", r_dest_sev))
    r_dest_lit = float(dest_data.get("light", r_dest_mod))

    r_tr_sev = float(trauma_data.get("severe", 0.0))
    r_tr_mod = float(trauma_data.get("moderate", r_tr_sev))
    r_tr_lit = float(trauma_data.get("light", r_tr_mod))

    r_b_3 = float(burns_data.get("degree_3", 0.0))
    r_b_2 = float(burns_data.get("degree_2", r_b_3))
    r_b_1 = float(burns_data.get("degree_1", r_b_2))

    r_r_4 = float(rad_data.get("degree_4", 0.0))
    r_r_3 = float(rad_data.get("degree_3", r_r_4))
    r_r_2 = float(rad_data.get("degree_2", r_r_3))
    r_r_1 = float(rad_data.get("degree_1", r_r_2))

    max_radius = max(r_dest_lit, r_tr_lit, r_b_1, r_r_1)
    max_area = math.pi * (max_radius ** 2)

    cur_lat = float(st.session_state.lat)
    cur_lon = float(st.session_state.lon)

    if st.session_state.epicenter_set:
        top_bar_left = f"Епіцентр: {cur_lat:.4f}, {cur_lon:.4f} | А4 альбомний"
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
        {"radius_km": r_dest_sev, "name": "Зона значних руйнувань (44.8 кПа)",                  "color": "#FF0000", "fill": True,  "fill_opacity": 0.40},
        {"radius_km": r_dest_mod, "name": "Зона помірних руйнувань (10.3 кПа)",                 "color": "#FF8C00", "fill": True,  "fill_opacity": 0.35},
        {"radius_km": r_dest_lit, "name": "Зона слабких руйнувань (3.45 кПа)",                  "color": "#FFD700", "fill": True,  "fill_opacity": 0.25},
        {"radius_km": r_tr_lit,   "name": "Зона травмування (легкі, середні та важкі травми)",  "color": "#1E90FF", "fill": False, "fill_opacity": 0.00},
        {"radius_km": r_b_1,      "name": "Зона опіків (опіки I-ІІІ ступенів)",                 "color": "#A52A2A", "fill": False, "fill_opacity": 0.00},
        {"radius_km": r_r_1,      "name": "Зона гострої променевої хвороби (ГПХ I-IV ступенів)", "color": "#FF69B4", "fill": False, "fill_opacity": 0.00},
    ]

    m = folium.Map(location=[cur_lat, cur_lon], zoom_start=st.session_state.zoom, tiles=None)
    m.add_child(folium.LatLngPopup())

    if st.session_state.base_layer == "OpenStreetMap":
        folium.TileLayer("openstreetmap", name="OpenStreetMap").add_to(m)
    else:
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri",
            name="Супутникова карта"
        ).add_to(m)

    if st.session_state.epicenter_set:
        zones_to_draw = [z for z in MAP_ZONE_STYLES if z["radius_km"] > 0.0]
        zones_to_draw.sort(key=lambda x: x["radius_km"], reverse=True)

        for zone in zones_to_draw:
            folium.Circle(
                location=[cur_lat, cur_lon],
                radius=zone["radius_km"] * 1000.0,
                color=zone["color"],
                fill=zone["fill"],
                fill_color=zone["color"],
                fill_opacity=zone["fill_opacity"],
                weight=2.5 if not zone["fill"] else 1.5,
                tooltip=f"{zone['name']} — {zone['radius_km']:.2f} км"
            ).add_to(m)

        folium.Marker(
            [cur_lat, cur_lon],
            popup=f"<b>Епіцентр вибуху</b><br>{cur_lat:.4f}, {cur_lon:.4f}",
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
        ("Зона значних руйнувань (44,8 кПа)", "#FF0000", True, f"{r_dest_sev:.2f} км"),
        ("Зона помірних руйнувань (10,3 кПа)", "#FF8C00", True, f"{r_dest_mod:.2f} км"),
        ("Зона слабких руйнувань (3,45 кПа)", "#FFD700", True, f"{r_dest_lit:.2f} км"),
        ("Зона травмування (легке, Р=20 кПа)", "#1E90FF", False, f"{r_tr_lit:.2f} км"),
        ("Зона опіків шкіри (I–III ст.)", "#A52A2A", False, f"{r_b_1:.2f} км"),
        ("Зона ГПХ (I–IV ст.)", "#FF69B4", False, f"{r_r_1:.2f} км"),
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

            coord_changed = (
                abs(new_lat - st.session_state.lat) > 1e-6
                or abs(new_lon - st.session_state.lon) > 1e-6
            )
            should_update = (
                (not st.session_state.epicenter_set and click_key != st.session_state.last_click_key)
                or (click_key != st.session_state.last_click_key and coord_changed)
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
        p_sev = density_sev * 1000.0
        p_mod = density_mod * 1000.0
        p_lit = density_lit * 1000.0
        p_ext = density_ext * 1000.0

        s_dest_sev = math.pi * (r_dest_sev ** 2)
        s_dest_mod = math.pi * max(0.0, (r_dest_mod ** 2) - (r_dest_sev ** 2))
        s_dest_lit = math.pi * max(0.0, (r_dest_lit ** 2) - (r_dest_mod ** 2))

        s_tr_sev = math.pi * (r_tr_sev ** 2)
        s_tr_mod = math.pi * max(0.0, (r_tr_mod ** 2) - (r_tr_sev ** 2))
        s_tr_lit = math.pi * max(0.0, (r_tr_lit ** 2) - (r_tr_mod ** 2))

        s_b_1 = math.pi * (r_b_1 ** 2)
        s_r_1 = math.pi * (r_r_1 ** 2)

        def pop_in_circle(r_target: float) -> float:
            if r_target <= 0.0:
                return 0.0

            r_in_sev = min(r_target, r_dest_sev)
            pop = math.pi * (r_in_sev ** 2) * p_sev

            if r_target > r_dest_sev and r_dest_mod > r_dest_sev:
                r_in_mod = min(r_target, r_dest_mod)
                area_mod = math.pi * max(0.0, (r_in_mod ** 2) - (r_dest_sev ** 2))
                pop += area_mod * p_mod

            if r_target > r_dest_mod and r_dest_lit > r_dest_mod:
                r_in_lit = min(r_target, r_dest_lit)
                area_lit = math.pi * max(0.0, (r_in_lit ** 2) - (r_dest_mod ** 2))
                pop += area_lit * p_lit

            if r_target > r_dest_lit:
                area_ext = math.pi * max(0.0, (r_target ** 2) - (r_dest_lit ** 2))
                pop += area_ext * p_ext

            return pop

        def pop_in_ring(r_inner: float, r_outer: float) -> float:
            if r_outer <= r_inner:
                return 0.0
            return max(0.0, pop_in_circle(r_outer) - pop_in_circle(r_inner))

        pop_dest_sev = pop_in_circle(r_dest_sev)
        pop_dest_mod = pop_in_ring(r_dest_sev, r_dest_mod)
        pop_dest_lit = pop_in_ring(r_dest_mod, r_dest_lit)
        pop_dest_total = pop_dest_sev + pop_dest_mod + pop_dest_lit

        has_trauma_sev = pop_in_circle(r_tr_sev)
        has_trauma_mod = pop_in_ring(r_tr_sev, r_tr_mod)
        has_trauma_lit = pop_in_ring(r_tr_mod, r_tr_lit)
        has_trauma_total = has_trauma_sev + has_trauma_mod + has_trauma_lit

        has_burns_3 = pop_in_circle(r_b_3)
        has_burns_2 = pop_in_ring(r_b_3, r_b_2)
        has_burns_1 = pop_in_ring(r_b_2, r_b_1)
        has_burns_total = pop_in_circle(r_b_1)

        has_rad_4 = pop_in_circle(r_r_4)
        has_rad_3 = pop_in_ring(r_r_4, r_r_3)
        has_rad_2 = pop_in_ring(r_r_3, r_r_2)
        has_rad_1 = pop_in_ring(r_r_2, r_r_1)
        has_rad_total = pop_in_circle(r_r_1)

        all_radii = sorted(list(set([
            0.0, r_dest_sev, r_dest_mod, r_dest_lit,
            r_tr_sev, r_tr_mod, r_tr_lit,
            r_b_3, r_b_2, r_b_1,
            r_r_4, r_r_3, r_r_2, r_r_1
        ])))

        pop_all_zones = 0.0
        total_casualties = 0.0

        for i in range(len(all_radii) - 1):
            r_in, r_out = all_radii[i], all_radii[i + 1]
            r_mid = (r_in + r_out) / 2.0
            ring_pop = pop_in_ring(r_in, r_out)

            in_any_dest = r_mid <= r_dest_lit
            has_tr = r_mid <= r_tr_lit
            has_b = r_mid <= r_b_1
            has_r = r_mid <= r_r_1

            if in_any_dest or has_tr or has_b or has_r:
                pop_all_zones += ring_pop
            if has_tr or has_b or has_r:
                total_casualties += ring_pop

        def fmt_int(val: float) -> str:
            return f"{int(round(val)):,}".replace(",", " ")

        def fmt_float(val: float) -> str:
            return f"{val:.2f}".replace(".", ",")

        res_col1, res_col2 = st.columns(2, gap="medium")

        with res_col1:
            html_losses = f"""<div class="results-card">
<div class="res-main-title">РОЗРАХУНКОВІ ДАНІ ВТРАТ НАСЕЛЕННЯ</div>
<div class="res-section-title">1. Кількість людей, які опинилися у зонах ураження:</div>
<div class="res-cat-1">• ВСЬОГО (з урахуванням зон руйнування, опіків і ГПХ): <span class="val-white">{fmt_int(pop_all_zones)} осіб</span></div>
<div class="res-cat-1">• У зонах руйнування (разом): <span class="val-white">{fmt_int(pop_dest_total)} осіб</span></div>
<div class="res-cat-2 color-sev">- зона значних руйнувань: <span class="val-white">{fmt_int(pop_dest_sev)} осіб</span></div>
<div class="res-cat-2 color-mod">- зона помірних руйнувань: <span class="val-white">{fmt_int(pop_dest_mod)} осіб</span></div>
<div class="res-cat-2 color-lit">- зона слабких руйнувань: <span class="val-white">{fmt_int(pop_dest_lit)} осіб</span></div>

<div class="res-section-title">2. Кількість постраждалих (за накладанням на зони руйнування):</div>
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

<div class="res-section-title">Радіуси та площа зони травмування від дії ударної хвилі та надмірного тиску (коло з окружністю синього кольору - вся зона травмування):</div>
<div class="res-cat-1 color-tr">• R зони травмування (легке) (Р=20 кПа) — <span class="val-white">{fmt_float(r_tr_lit)} км</span> (площа кільця — <span class="val-white">{fmt_float(s_tr_lit)} кв.км</span>)</div>
<div class="res-cat-1 color-tr">• R зони травмування (середнє) (Р=50 кПа) — <span class="val-white">{fmt_float(r_tr_mod)} км</span> (площа кільця — <span class="val-white">{fmt_float(s_tr_mod)} кв.км</span>)</div>
<div class="res-cat-1 color-tr">• R зони травмування (важке) (Р=100 кПа) — <span class="val-white">{fmt_float(r_tr_sev)} км</span> (площа кола — <span class="val-white">{fmt_float(s_tr_sev)} кв.км</span>)</div>

<div class="res-section-title">Радіуси та площа зон ураження від світлового та іонізуючого випромінювання:</div>
<div class="res-cat-1 color-b">• R зони опіків шкіри без захисту (I-ІІІ ступенів) (коло з окружністю коричневого кольору) — <span class="val-white">{fmt_float(r_b_1)} км</span> (площа — <span class="val-white">{fmt_float(s_b_1)} кв.км</span>)</div>
<div class="res-cat-1 color-r">• R зони гострої променевої хвороби (І-ІV ступенів) (коло з окружністю рожевого кольору) — <span class="val-white">{fmt_float(r_r_1)} км</span> (площа — <span class="val-white">{fmt_float(s_r_1)} кв.км</span>)</div>
</div>"""
            st.markdown(html_radii, unsafe_allow_html=True)

        # --- БЛОК 6: ДРУК КАРТИ (PDF) ТА ЕКСПОРТ РОЗРАХУНКІВ (CSV) ---
        st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-header">Збереження карти та розрахунків</div>', unsafe_allow_html=True)

        losses_rows = [
            ("Всього у зонах ураження", int(round(pop_all_zones))),
            ("У зонах руйнування (разом)", int(round(pop_dest_total))),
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
            ("Зона значних руйнувань (44,8 кПа)", f"{r_dest_sev:.2f}", f"{s_dest_sev:.2f}"),
            ("Зона помірних руйнувань (10,3 кПа)", f"{r_dest_mod:.2f}", f"{s_dest_mod:.2f}"),
            ("Зона слабких руйнувань (3,45 кПа)", f"{r_dest_lit:.2f}", f"{s_dest_lit:.2f}"),
            ("Травмування легке (20 кПа)", f"{r_tr_lit:.2f}", f"{s_tr_lit:.2f}"),
            ("Травмування середнє (50 кПа)", f"{r_tr_mod:.2f}", f"{s_tr_mod:.2f}"),
            ("Травмування важке (100 кПа)", f"{r_tr_sev:.2f}", f"{s_tr_sev:.2f}"),
            ("Опіки шкіри (І-ІІІ ступенів)", f"{r_b_1:.2f}", f"{s_b_1:.2f}"),
            ("Гостра променева хвороба (І-IV ступенів)", f"{r_r_1:.2f}", f"{s_r_1:.2f}"),
        ]

        csv_buf = io.StringIO()
        writer = csv.writer(csv_buf, delimiter=";")
        writer.writerow(["Параметр", "Значення"])
        writer.writerow(["Потужність вибуху (Кт)", yield_val])
        writer.writerow(["Широта (Lat)", f"{cur_lat:.4f}"])
        writer.writerow(["Довгота (Lon)", f"{cur_lon:.4f}"])
        writer.writerow(["Щільність — зона значних руйнувань (тис./км²)", f"{density_sev:.1f}"])
        writer.writerow(["Щільність — зона помірних руйнувань (тис./км²)", f"{density_mod:.1f}"])
        writer.writerow(["Щільність — зона слабких руйнувань (тис./км²)", f"{density_lit:.1f}"])
        writer.writerow(["Щільність — поза зоною слабких руйнувань (тис./км²)", f"{density_ext:.1f}"])
        writer.writerow([])
        writer.writerow(["Показник втрат", "Кількість (осіб)"])
        writer.writerows(losses_rows)
        writer.writerow([])
        writer.writerow(["Зона ураження", "Радіус (км)", "Площа (кв. км)"])
        writer.writerows(radii_rows)

        st.markdown('<div class="export-buttons-marker"></div>', unsafe_allow_html=True)
        dl_col1, dl_col2 = st.columns(2, gap="medium")
        with dl_col1:
            print_clicked = st.button("ДРУК КАРТИ (PDF)", key="btn_print_pdf", use_container_width=True)
        with dl_col2:
            st.download_button(
                label="ЗБЕРЕГТИ РОЗРАХУНКИ (CSV)",
                data=csv_buf.getvalue().encode("utf-8-sig"),
                file_name=f"cbrnu_blast_{cur_lat:.4f}_{cur_lon:.4f}.csv",
                mime="text/csv",
                key="btn_export_csv",
                use_container_width=True,
            )

        if print_clicked:
            components.html(
                """
                <script>
                    try { window.parent.print(); } catch (e) { window.print(); }
                </script>
                """,
                height=0,
            )
