import streamlit as st

from core.export import (
    SUPPORTED_FORMATS,
    mesh_to_bytes,
    validate_export,
)
from ui.theme import page_header, section_header


def render():
    page_header(
        "3D Model Export",
        "Validate and package the reconstructed placental surface mesh for 3D printing or external CAD/surgical review.",
        eyebrow="Step 4 · Clinical Export",
        badge="STL / PLY / OBJ",
    )

    mesh = st.session_state.get("mesh")

    if mesh is None:
        st.warning(
            "No 3D model is available. Please generate a 3D reconstruction first."
        )
        st.info(
            "Open the 3D Processing or Four-Up Dashboard module to generate the 3D surface model."
        )
        return

    section_header(
        "Active Model Summary",
        "Geometry metrics of the mesh currently staged for export",
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Vertices", f"{len(mesh.vertices):,}")
    col2.metric("Faces", f"{len(mesh.faces):,}")
    col3.metric("Surface Area", f"{mesh.area:,.2f} mm²")
    col4.metric("Watertight", "Yes" if mesh.is_watertight else "No")

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    cfg_col, dl_col = st.columns(2, gap="medium")

    with cfg_col:
        with st.container(border=True):
            section_header(
                "Export Settings",
                "Select target 3D file format and output filename",
            )

            file_format = st.selectbox(
                "Select Export Format",
                SUPPORTED_FORMATS,
                format_func=lambda x: x.upper(),
            )

            file_name = st.text_input(
                "File Name",
                value="PAS3D_Reconstruction",
            )

            st.caption(
                "Supported formats: STL (stereolithography / 3D printing), PLY (polygon), and OBJ (Wavefront)."
            )

            if st.button(
                "Prepare Export",
                type="primary",
                use_container_width=True,
            ):
                try:
                    validation = validate_export(mesh, file_format)

                    if isinstance(validation, dict):
                        if not validation.get("valid", False):
                            st.error(
                                "Export validation failed. Please check the mesh."
                            )
                            return
                    elif validation is False:
                        st.error("Export validation failed.")
                        return

                    file_data = mesh_to_bytes(mesh, file_format)

                    if not file_data:
                        st.error("Could not generate the export file.")
                        return

                    st.session_state["export_data"] = file_data
                    st.session_state["export_format"] = file_format
                    st.session_state["export_filename"] = file_name

                    st.success(
                        f"{file_format.upper()} file prepared successfully."
                    )

                except Exception as error:
                    st.error(f"Export failed: {error}")

    with dl_col:
        with st.container(border=True):
            section_header(
                "Download Package",
                "Validated binary or ASCII mesh ready for workstation export",
            )

            export_data = st.session_state.get("export_data")
            export_format = st.session_state.get("export_format")
            export_filename = st.session_state.get("export_filename")

            if (
                export_data is not None
                and export_format is not None
                and export_filename
            ):
                size_kb = len(export_data) / 1024.0
                st.markdown(
                    (
                        f'<table class="pas-kv-table" style="margin-bottom:12px;">'
                        f'<tr><td class="pas-kv-label">Output File</td><td class="pas-kv-val">{export_filename}.{export_format}</td></tr>'
                        f'<tr><td class="pas-kv-label">Format</td><td class="pas-kv-val">{export_format.upper()}</td></tr>'
                        f'<tr><td class="pas-kv-label">Package Size</td><td class="pas-kv-val">{size_kb:,.2f} KB</td></tr>'
                        f'</table>'
                    ),
                    unsafe_allow_html=True,
                )

                st.download_button(
                    label=f"Download {export_format.upper()} File",
                    data=export_data,
                    file_name=f"{export_filename}.{export_format}",
                    mime="application/octet-stream",
                    type="primary",
                    use_container_width=True,
                )

                st.success("Your 3D model is ready for download.")
            else:
                st.info(
                    "Configure the format and filename on the left, then click Prepare Export to build the download file."
                )
