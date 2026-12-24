"""TÜBİTAK 2204-A jüri paneli."""

from pathlib import Path

import streamlit as st
from scenarios import CONTROL, DEFAULTS, HOTEL, ROOM
from views import controls, dashboard, hotel_view, laboratory_view

st.set_page_config(page_title="Otel Klima Yükü Yönetimi", layout="wide")
st.html(Path(__file__).with_name("panel.css"))
with st.container(gap="xxsmall"):
    st.caption("TÜBİTAK 2204-A")
    with st.container(
        horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"
    ):
        st.title("Otel Klima Yükü Yönetimi", anchor=False)
        st.markdown("**Simülasyon verisi**")
    section = st.segmented_control(
        "Bölüm",
        list(DEFAULTS),
        default=CONTROL,
        required=True,
        key="section",
        label_visibility="collapsed",
        width="stretch",
    )
title, view = {
    ROOM: ("Tek Oda Laboratuvarı", laboratory_view),
    HOTEL: ("25 Odalı Normal Otel (2A)", hotel_view),
    CONTROL: ("Akıllı Yönetim (A ve D, 2B)", dashboard),
}[section]
st.subheader(title, anchor=False)
result, filename = controls(section)
view(result, filename)
