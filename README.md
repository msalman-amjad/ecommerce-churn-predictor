# E-Commerce Churn Predictor

This project estimates the chance that an existing customer makes **no purchase in the next 90 days**. The web app supports single predictions and spreadsheet uploads. The API serves a scikit-learn logistic regression trained on historical orders from a UK online retailer.

## Data and evaluation

Source: [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online-retail), Daqing Chen, DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), CC BY 4.0. Download and unzip the official workbook. The code excludes rows with no customer ID, cancelled invoices, and nonpositive quantities or prices.

The model uses the 180 days before each cutoff to compute three features:

| Input | Meaning |
| --- | --- |
| `days_since_purchase` | Whole days since the most recent qualifying purchase |
| `order_count` | Frequency, the number of distinct invoices during the lookback |
| `total_spend` | Sum of quantity × unit price in GBP during the lookback |

The training cutoff is June 1, 2011 (2,659 customers). The test cutoff is September 1, 2011 (2,772 customers). Label windows are separate, and test inputs use only activity prior to their cutoff. Some customers are present in both snapshots, which reflects the task of scoring an existing customer base. Inactivity is a proxy for churn. It can include customers who purchase again after the 90-day horizon.

| Model | Test ROC-AUC | Test average precision |
| --- | ---: | ---: |
| Constant prior | 0.500 | 0.393 |
| Recency only | 0.658 | 0.545 |
| Recency and spend | 0.715 | 0.578 |
| Recency, frequency and spend | 0.727 | 0.581 |

Adding purchase frequency improved ROC-AUC by about 0.012 over recency and spend. The typical test customer had two orders in the lookback. See [model_metrics.json](backend/model_metrics.json) for the full metrics. These results describe one historical retailer and one later cohort.

## Run

Use Python 3.12 for the checked-in model. From the repository root, in a virtual environment:

```sh
python -m pip install -r requirements.txt
python -m uvicorn backend.api:app --reload
```

Open [the API docs](http://127.0.0.1:8000/docs). In a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open <http://localhost:3000>. Upload a CSV or Excel sheet with `days_since_purchase`, `order_count`, and `total_spend`. Enter spend in GBP. Production builds default to the project's Render API, and the API allows the project's Vercel frontend by default. For another environment, set `NEXT_PUBLIC_PREDICTION_API_URL` to the complete prediction endpoint and set the backend's `CORS_ORIGINS` to the frontend origin. To use a local API from a local production build, copy `frontend/.env.example` to `frontend/.env.local` before building.

## Retrain

```sh
python backend/01_data_preprocessing.py "/path/to/Online Retail.xlsx"
python backend/02_model_training.py
```

The UCI release is a fixed historical snapshot. Retraining is useful when a newer set of orders has a complete 90-day outcome window. Keep outcome windows separate when comparing models.
