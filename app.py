import streamlit as st

from ui.theme import apply_theme, show_footer
from ui.pages import (
    upload,
    viewer,
    model3d,
    dashboard,
    export,
    stl_viewer
)


apply_theme()


st.markdown(
    '<div style="background: linear-gradient(110deg, #05080F, #0F2A52); '
    'border: 1px solid #28558C; border-radius: 10px; '
    'padding: 22px 28px; margin-bottom: 18px;">'
    '<h1 style="color: #FFFFFF; font-size: 44px; font-weight: 800; '
    'margin: 0; letter-spacing: 1.5px; line-height: 1.1;">PAS-3D</h1>'
    '<p style="color: #BBD7F7; font-size: 18px; margin: 6px 0 0 0;">'
    'Placenta Accreta Spectrum | MRI Visualization and 3D Reconstruction</p>'
    '</div>',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<div style="padding: 12px 10px; text-align: center; '
    'border-bottom: 1px solid #263D5F; margin-bottom: 15px;">'
    '<h2 style="color: #60A5FA; font-size: 24px; margin: 0;">PAS-3D</h2>'
    '<p style="color: #9BAEC8; font-size: 11px; margin-top: 4px;">'
    'Placenta Accreta Spectrum</p>'
    '</div>',
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "MRI Upload",
        "Four-Up Dashboard",
        "2D Viewer",
        "3D Processing",
        "Export STL",
        "STL Model Viewer"
    ],
    key="main_navigation"
)


if page == "MRI Upload":
    upload.render()

elif page == "Four-Up Dashboard":
    dashboard.render()

elif page == "2D Viewer":
    viewer.render()

elif page == "3D Processing":
    model3d.render()

elif page == "Export STL":
    export.render()

elif page == "STL Model Viewer":
    stl_viewer.render()


show_footer()