# PAS-3D – Placenta Accreta Spectrum MRI Visualization and 3D Reconstruction

## About the Project

PAS-3D is an academic research project developed to visualize MRI data related to Placenta Accreta Spectrum (PAS). It provides an interactive platform for viewing MRI images, visualizing segmentation masks and generating 3D models.

## Features

- MRI data upload (DICOM and NIfTI formats).
- Axial, coronal and sagittal MRI visualization.
- Segmentation mask overlay.
- 3D model reconstruction.
- 3D mesh smoothing and decimation.
- Interactive 3D model visualization.
- STL model export.

## Technologies Used

- Python
- Streamlit
- NumPy
- NiBabel
- Pydicom
- Plotly
- Trimesh

## Project Structure

```text
PAS-3D/
├── core/
├── tests/
├── ui/
│   └── pages/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Execution

**1. Clone the repository**

```bash
git clone https://github.com/usnithya/PAS-3D.git
cd PAS-3D
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

**3. Activate the environment (Windows)**

```bash
venv\Scripts\activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Run the application**

```bash
streamlit run app.py
```

## Application Workflow

1. Upload MRI data.
2. View MRI images in three anatomical planes.
3. Load and visualize segmentation masks.
4. Generate a 3D reconstruction.
5. Smooth and optimize the 3D model.
6. View and export the reconstructed model.

## Project Status

Academic research prototype under development.

## Disclaimer

This project is intended for educational and research purposes only. It is not a clinically validated diagnostic system.

## Contributors

Developed collaboratively by a team of three members.

