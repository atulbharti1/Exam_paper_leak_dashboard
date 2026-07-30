# Exam_paper_leak_dashboard
Interactive dashboard tracking exam paper leak incidents across India (2004–2026), comparing patterns across government eras, states, and enforcement actions.
cat > README.md << 'EOF'
# India Exam Paper Leak Dashboard (2004–2026)

An interactive dashboard tracking documented exam paper leak incidents across India, built to explore patterns across government eras, states, and enforcement responses.

## What it shows

- **Era comparison** — total and per-year leak incidents under UPA (2004–2014) vs NDA (2014–present)
- **State-wise breakdown** — which states report the most incidents, overall and by era
- **Response patterns** — what actions followed each leak (exam cancellations, arrests, retests, investigations), both as combined patterns and individual action frequency
- **Interactive explorer** — filter by era and state to see year-by-year trends, with drill-down into individual incidents

## Data source

Built on the [India Paper Leaks (2004–2026)](https://www.kaggle.com/datasets/sujaynadkarni/india-paper-leaks-from-2004-to-2026) dataset from Kaggle, compiled from public news sources.

## Tech stack

- **Streamlit** — dashboard framework
- **Plotly** — interactive charts
- **Pandas** — data cleaning and analysis
- **KaggleHub** — dataset access

## Running locally

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

You'll need a Kaggle account and API credentials (`kaggle.json`) for the dataset download — see [Kaggle's API documentation](https://www.kaggle.com/docs/api).

## Notes on the data

- Numeric fields like arrests, convictions, and aspirants affected are incomplete for many incidents — dashboard figures reflect only reported cases, not necessarily the true total.
- Action-taken categories are not mutually exclusive; an incident can involve multiple simultaneous responses (e.g. arrest + investigation), so related percentages will not sum to 100%.
EOF
