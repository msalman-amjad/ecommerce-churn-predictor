# E-Commerce Churn Predictor

A coursework-style churn prediction demo with a logistic regression model, a FastAPI backend, and a Next.js frontend. The web app supports individual predictions and batch uploads with Excel export.

## Run the API

Use a Python environment and run these commands from the repository root:

```sh
python -m pip install -r requirements.txt
python -m uvicorn backend.api:app --reload
```

Open the local [API documentation](http://127.0.0.1:8000/docs). `POST /` accepts `days_since_purchase`, `total_spend`, and `subscription_type` (0 for Basic, 1 for Premium). It returns `churn_prediction` (0 or 1).

## Run the frontend

Use Node.js 20.9 or newer. From the repository root:

```sh
cd frontend
npm ci
npm run dev
```

Open <http://localhost:3000>. The frontend uses the hosted Render API by default. For an entirely local run, set the `API_URL` constant in [frontend/src/app/page.tsx](frontend/src/app/page.tsx) to `http://127.0.0.1:8000/` before starting the frontend.

## Retrain

From the repository root, run:

```sh
python backend/01_data_preprocessing.py
python backend/02_model_training.py
```

The first script reads `backend/dataset_5000.csv` and writes `backend/cleaned_dataset.csv`. The second trains on an 80/20 split, prints holdout accuracy, and saves `backend/churn_model.pkl`. That score describes the bundled data and split. Evaluate on representative customer data before using predictions for retention decisions.

To build the API image, run `docker build -f DockerFile -t churn-api .` from the root. The image runs Uvicorn on port 7860.
