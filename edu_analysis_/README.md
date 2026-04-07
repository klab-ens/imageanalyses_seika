# EdU image analysis pipeline

Python pipeline for paired DAPI/EdU TIFF images.

## Primary workflow
1. Segment nuclei from DAPI using Gaussian smoothing, rolling-ball background subtraction, Sauvola thresholding, cleanup, and watershed.
2. Derive a single global EdU threshold from control images using Otsu thresholding on mean nuclear EdU intensity.
3. Quantify image-level EdU positivity per image.
4. Optionally derive organoid-level summaries from approximate organoid masks generated from blurred DAPI signal.

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configure
```bash
cp config.example.yaml config.yaml
```

## Run image-level analysis
```bash
PYTHONPATH=src python -m edu_analysis.cli --config config.yaml --mode image
```

## Run organoid-level analysis
```bash
PYTHONPATH=src python -m edu_analysis.cli --config config.yaml --mode organoid
```

## Plot
```bash
PYTHONPATH=src python scripts/make_summary_plot.py --config config.yaml --input results/image_level_results.csv
```

