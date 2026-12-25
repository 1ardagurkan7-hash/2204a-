"""TÜBİTAK 2204-A jüri paneli."""

import sys
from pathlib import Path

_SRC = str(Path(__file__).resolve().parents[1] / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

import streamlit as st
from scenarios import CONTROL, DEFAULTS, HOTEL, ROOM
from views import controls, dashboard, hotel_view, laboratory_view

st.set_page_config(
    page_title="Otel Klima Yükü Yönetimi · TÜBİTAK 2204-A", layout="wide"
)
st.html(Path(__file__).with_name("panel.css"))

with st.container(key="topbar", gap="xxsmall"):
    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
        gap="small",
    ):
        st.title("Otel Klima Yükü Yönetimi", anchor=False)
        st.markdown("**TÜBİTAK 2204-A · Simülasyon verisi**")
    section = st.segmented_control(
        "Bölüm",
        list(DEFAULTS),
        format_func=lambda key: (
            f"{(st.session_state.get('result_' + HOTEL) or (DEFAULTS[HOTEL],))[0]['room_count']} Odalı Otel"
            if key == HOTEL
            else key
        ),
        default=CONTROL,
        required=True,
        key="section",
        label_visibility="collapsed",
        width="stretch",
    )

view = {
    ROOM: laboratory_view,
    HOTEL: hotel_view,
    CONTROL: dashboard,
}[section]
result, filename, scenario = controls(section)
view(result, filename, scenario)
