# VineVista Estates - Wine Quality Analytics

Interactive analytics platform built for VineVista Estates, combining the
company's separate red and white wine lab records into one dataset and
exposing it through a Plotly Dash dashboard.

## Repository structure

```
data/                    
  winequality-red.csv
  winequality-white.csv
  wine_combined_clean.csv   
        

notebook/                 
  wine_analysis.ipynb       
  clean_data.py             

dash_app/                  
  app.py                    
  data_loader.py             
  pages/                    
  assets/style.css           
  data/wine_combined_clean.csv  
  requirements.txt

report/
  VineVista_Wine_Analysis_Report.pdf
```

## Running the dashboard locally

```
cd dash_app
python -m venv .venv
source .venv/Scripts/activate       
pip install -r requirements.txt
python app.py
```

The app runs at `http://127.0.0.1:8050`.


## Deployment

The app is deploymed to Plotly Cloud :
Conforming to the link : https://55ebce54-9733-4ddb-9dcc-08e4e5c5a888.plotly.app/
Deploy `dash_app/` as the app root.

## Data source

Physicochemical measurements and quality scores for red and white
"Vinho Verde" wine, originally published by Cortez et al. (2009),
Decision Support Systems, 47(4):547-553.
