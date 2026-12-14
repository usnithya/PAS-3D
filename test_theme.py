
import streamlit as st

from ui.theme import (
    apply_theme,
    page_header,
    metric_card,
    show_footer
)

apply_theme()

page_header(
    "PAS-3D Dashboard",
    "Placenta Accreta Spectrum MRI Visualization"
)

st.success("Theme loaded successfully!")

col1, col2, col3 = st.columns(3)

with col1:
    metric_card("MRI Status", "Uploaded")

with col2:
    metric_card("3D Model", "Pending")

with col3:
    metric_card("Export", "Available")

show_footer()
