# TariffTwin — Google Cloud Run Serverless API

A containerized serverless REST API deployed on **Google Cloud Run** using Python (Flask + Gunicorn) and Google Cloud Buildpacks to simulate palm oil import tariff impacts in real time.

## Endpoints
- `GET /` — Service health & metadata check
- `POST /simulate` — Computes landed import cost (₹/MT), domestic retail price (₹/kg), elasticity-adjusted demand, and customs revenue (₹ Crores)
- `GET /history` — Returns recent simulation runs

## Deployment Command
```bash
gcloud run deploy tarifftwin-api --source . --region asia-south1 --allow-unauthenticated
