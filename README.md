# care-transition-efficiency-analytics---ML-Project---2-
Data-driven analysis of HHS care transitions, placement outcomes, and operational trends using Python, statistical analysis, and data visualization.
# Care Transition Efficiency & Placement Outcome Analytics

## 📌 Project Overview

A data analytics project focused on analyzing care transition efficiency, placement outcomes, and operational trends in the U.S. Department of Health and Human Services (HHS) Unaccompanied Alien Children (UAC) program.

The project uses Python, statistical analysis, and data visualization to identify trends and relationships in historical data.

## 🎯 Project Objectives

- Analyze historical HHS and CBP operational data.
- Perform data cleaning and preprocessing.
- Explore monthly and quarterly trends.
- Analyze care transitions, transfers, and discharges.
- Identify statistical relationships between key indicators.
- Generate meaningful insights through data visualization.

## 🛠️ Tech Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- Google Colab

## 📊 Dataset Overview

- Total Records: 720
- Missing Values After Cleaning: 0
- Date Range: January 2023 – December 2025
- Quarterly Analysis: 12 Quarters
- Date Coverage Completeness: 66.98%

## 🔍 Key Findings

- CBP custody-related figures decreased by 86.31% in the 2025 comparison.
- HHS care-related figures decreased by 67.44%.
- CBP apprehensions decreased by 90.24%.
- Transfers decreased by 91.00%.
- Discharges decreased by 88.19%.
- HHS-related figures and discharges showed a Pearson correlation of 0.921.
- CBP-related figures and apprehensions showed a Pearson correlation of 0.951.

*Note: Findings are descriptive and do not establish causal relationships.*

## 📁 Project Structure

```text
Care-Transition-Analytics/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   └── care_transition_analysis.ipynb
│
├── outputs/
│   ├── charts/
│   └── reports/
│
├── README.md
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/care-transition-efficiency-analytics.git
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## ▶️ How to Run

1. Clone the repository.
2. Install the required dependencies.
3. Open the Jupyter Notebook in Google Colab.
4. Load the dataset.
5. Execute the notebook cells sequentially.
6. Explore the analysis and visualizations.

## 📈 Project Outcomes

- Data cleaning and preprocessing.
- Exploratory Data Analysis (EDA).
- Monthly and quarterly trend analysis.
- Statistical correlation analysis.
- Data visualization and interpretation.
- Evidence-based analytical insights.

## ⚠️ Disclaimer

This project is developed for educational and analytical purposes. Results are based on the available historical dataset and should not be interpreted as official policy conclusions.

## 👨‍💻 Author

**Vedansh Kumar Sahu**

B.Tech | Computer Science & Engineering

- GitHub: [Vedansh5674](https://github.com/Vedansh5674)

## Interactive Streamlit Dashboard

The repository includes an interactive dashboard in `care-transition-analytics/`. It analyzes the aggregate CBP and HHS care-transition observations and provides date filters, trend charts, anomaly flags, correlation statistics, period comparisons, and report downloads.

### Run locally

```powershell
cd care-transition-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

The dashboard reads its five source tables from `care-transition-analytics/data/` and six correlation exports from `care-transition-analytics/outputs/`. `care_transition_outputs/` contains the project’s exported CSV results.
