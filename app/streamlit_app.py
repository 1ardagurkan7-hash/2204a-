"""TÜBİTAK 2204-A jüri paneli · tek ekran akışı."""

import sys
from pathlib import Path

_SRC = str(Path(__file__).resolve().parents[1] / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

import streamlit as st
from views import render

st.set_page_config(
    page_title="Otel Klima Yükü Yönetimi · TÜBİTAK 2204-A",
    layout="wide",
)
st.title("TÜBİTAK 2204-A · Otel Klima Yükü Yönetimi Simülatörü", anchor=False)
st.caption("Sentetik simülasyon · sonuçlar saha ölçümü değildir.")
render()
