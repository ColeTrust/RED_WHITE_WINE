# VineVista Estates - Wine Quality Analytics

Interactive analytics platform built for VineVista Estates, combining the
company's separate red and white wine lab records into one dataset and
exposing it through a Plotly Dash dashboard.

## Repository structure

```
data/                    raw and cleaned datasets
  winequality-red.csv
  winequality-white.csv
  wine_combined_clean.csv   combined, de-duplicated master dataset
  cleaning_log.txt          console log from the cleaning script

notebook/                 analysis notebook
  wine_analysis.ipynb       data integration, cleaning, EDA, research questions
  clean_data.py             standalone script version of the cleaning step

dash_app/                  the dashboard application
  app.py                    entry point, navigation, page registry
  data_loader.py             shared data loading helpers
  pages/                     one file per dashboard section
  assets/style.css           theme
  data/wine_combined_clean.csv   local copy of the dataset used by the app
  requirements.txt

report/
  VineVista_Wine_Analysis_Report.pdf
```

## Running the dashboard locally

```
cd dash_app
python -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

The app runs at `http://127.0.0.1:8050`.

## Running the notebook

```
cd notebook
pip install jupyter pandas numpy plotly kaleido statsmodels
jupyter notebook wine_analysis.ipynb
```

## Deployment

The app is structured for deployment to Plotly Cloud / Dash Enterprise:
`dash_app/app.py` exposes `server` (the underlying Flask instance) for a
WSGI entry point, and `dash_app/requirements.txt` lists everything needed
to build the environment. Deploy `dash_app/` as the app root.

## Data source

Physicochemical measurements and quality scores for red and white
"Vinho Verde" wine, originally published by Cortez et al. (2009),
Decision Support Systems, 47(4):547-553.
