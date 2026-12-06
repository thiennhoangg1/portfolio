---
title: Thyroid Clinical Risk Service
tagline: A calibrated model that predicts whether a thyroid patient's next TSH test will come back out of range, served as a FastAPI service with explanations.
year: "2026"
role: Solo developer
stack: [Python, XGBoost, scikit-learn, FastAPI, Docker, SHAP]
kind: side
order: 4
areas: [ml, software]
featured: true
impact: "Beats the guideline rule on 25,282 external events: AUROC 0.742 vs 0.672"
cover: ../../assets/projects/thyroid/cover.png
coverCaption: "The model's answer for an example patient (synthetic inputs), in front of its ROC curves against the guideline rule."
coverAlt: "The clinician view's result card (consider increasing the dose, recheck in about 6 weeks, 45% chance the next TSH is out of range) over ROC curves comparing the calibrated model with the guideline rule"
gallery:
  - src: ../../assets/projects/thyroid/clinic-arm2.png
    caption: "Clinician view with a built-in example patient (synthetic inputs)."
  - src: ../../assets/projects/thyroid/roc.png
    caption: "ROC curves: the calibrated model against the guideline rule on held-out MIMIC-III and external MIMIC-IV data."
  - src: ../../assets/projects/thyroid/clinic-arm1.png
    caption: "The clinician view for a new patient, using a built-in example case (synthetic inputs)."
  - src: ../../assets/projects/thyroid/calibration.png
    caption: "Calibration on the external MIMIC-IV set, before and after isotonic calibration (ECE 0.029 → 0.020)."
  - src: ../../assets/projects/thyroid/latency.png
    caption: "Load test of POST /predict on one uvicorn worker: about 700 requests a second at a 12 ms median."
  - src: ../../assets/projects/thyroid/api-docs.png
    caption: "The service's interactive docs: a synthetic request returns the calibrated risk, the guideline flag, and the top SHAP explanations."
---

Patients on levothyroxine get their TSH checked again weeks or months later to see if their dose is still right. The usual rule of thumb is simple: if today's TSH is out of range, expect trouble at the next check. I built a model that estimates that risk more accurately and a service that returns it with an explanation.

## The model

- **Task:** predict whether the follow-up TSH will be out of range, from one lab result plus the patient's dose, history, and medications.
- **XGBoost + isotonic calibration**, so a predicted 30% means roughly 30%.
- **Patient-grouped split:** every patient is entirely in training or entirely in test, with 0 overlap, so the model is never graded on someone it has already seen.

## Results

- **Held-out MIMIC-III:** AUROC **0.714** vs **0.673** for the guideline rule. A paired bootstrap over patients puts the gain between **+0.019 and +0.064**.
- **External MIMIC-IV:** on 25,282 events from the later MIMIC-IV database (2013 onward), never used in training, AUROC **0.742** vs **0.672**, with calibration error falling from **0.029 to 0.020**.

## The service

- **FastAPI + Docker:** `POST /predict` returns the calibrated risk, the guideline flag, and the top SHAP feature contributions, so a clinician can see why.
- **Input validation:** out-of-range or unknown fields are rejected before they reach the model.
- **Fast:** about **700 requests a second** at a **~12 ms** median latency on a single worker.
- **Clinician view:** a lightweight web page (Python standard library) that shows the guideline next step and the model's risk for one patient. The screenshots use its built-in example patients.
- **61 tests** across the data pipeline and the API.

The code and data stay private: MIMIC is shared under a PhysioNet data use agreement, so this page shows only aggregate results.
