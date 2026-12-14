# Care Transition Analytics

An interactive Streamlit analytics platform for aggregate daily observations of CBP custody and HHS care. The app reads the existing five analytical CSVs in `data/` and six exported correlation tables in `outputs/`; it does not modify source CSVs.

## Features

- Date-filtered executive KPIs and observed-value trend charts with 7/30-observation rolling averages.
- Monthly and quarterly descriptive summaries; no missing dates are interpolated.
- Global IQR, prior-observation rolling z-score, and robust median/MAD anomaly flags with reasons.
- Pearson and Spearman correlation, pairwise Pearson p-values, and pre-2025 versus 2025 mean comparisons.
- Exploratory one-break mean-shift scan with before/after means and visual marker.
- Two-range descriptive comparisons and filtered CSV, Excel workbook, and PDF executive report downloads.

## Run on Windows

Open PowerShell in this folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If activation is blocked:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Inputs

`data/` contains cleaned observations, KPI dataset, monthly and quarterly summaries, and the IQR export. `outputs/` contains overall and period-specific Pearson/Spearman matrices. The app recalculates analyses from the cleaned aggregate observations for the selected range.

## Interpretation limits

All values are aggregate. Stock averages and activity sums are distinct descriptive summaries. Activity-to-stock ratios are not processing speeds or placement success rates. No individual processing or reunification times can be inferred. Correlation is not causation. Pearson p-values assume independent paired observations; serial dependence and multiple comparisons may overstate evidence. Rolling windows count observed records rather than calendar days. Anomaly flags and the exploratory single-break change point scan do not verify real-world events or their causes. Missing reporting dates remain missing; no interpolation occurs. Original CSVs are read-only.
