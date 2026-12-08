# Vehicle Emissions Analytics (Streamlit)
Run: `pip install -r requirements.txt` then `streamlit run app.py`

- `build_moves_data.py <folder>` rebuilds `data/*.csv.gz` from the three raw state MOVES CSVs
- `train_models.py` retrains the EPA CO / NOx models (needs the EPA workbook in this folder); the app also does this automatically on first run (about 15 s)
- `insights.py` data logic, `predictor.py` model wrapper, `app.py` the website
