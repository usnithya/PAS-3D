import streamlit as st

from ui.theme import (
    apply_theme,
    render_app_header,
    render_sidebar_brand,
    render_sidebar_study_status,
    show_footer,
)
from ui.pages import (
    upload,
    viewer,
    model3d,
    dashboard,
    export,
    stl_viewer,
)


apply_theme()

render_sidebar_brand()

page = st.sidebar.radio(
    "WORKSTATION MODULES",
    [
        "MRI Upload",
        "Four-Up Dashboard",
        "2D Viewer",
        "3D Processing",
        "Export STL",
        "STL Model Viewer",
    ],
    key="main_navigation",
)

render_sidebar_study_status()

render_app_header()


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
