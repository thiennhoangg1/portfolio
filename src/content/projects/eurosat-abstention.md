---
title: "When Should a Satellite Classifier Say \"I Don't Know\"?"
tagline: A study of how image classifiers abstain on satellite imagery, and how that breaks when the images get worse. Written up as a 6-page workshop-style paper.
year: "2026"
role: Solo researcher
stack: [Python, PyTorch, torchvision, NumPy, SciPy]
kind: side
order: 4
areas: [ml]
featured: true
impact: "Abstaining cuts clean error 86%, but heavy noise makes the model abstain less, not more"
paper: /papers/eurosat-abstention.pdf
cover: ../../assets/projects/eurosat/cover-tiles.png
coverCaption: "Real EuroSAT tiles, and one tile under the study's noise and cloud corruptions. Imagery: EuroSAT (Helber et al.), MIT license."
coverAlt: "A mosaic of EuroSAT satellite tiles, one column per land-cover class, above one residential tile degrading through noise and cloud"
gallery:
  - src: ../../assets/projects/eurosat/shift-abstention.png
    caption: "As noise grows, the model abstains less while accuracy collapses; under cloud, abstention rises."
  - src: ../../assets/projects/eurosat/risk-coverage.png
    caption: "On clean images, answering only the 90% the model is most confident about cuts error from 1.91% to 0.27%."
  - src: ../../assets/projects/eurosat/examples.png
    caption: "Two test tiles under each of the 12 corruptions (noise, blur, brightness, cloud at 3 severities), next to the clean image."
---

A classifier that can say "I don't know" should do it most when its inputs are bad. I tested whether that actually happens for satellite imagery, inspired by Wen et al. (EMNLP Findings 2024), who studied the same question for LLMs.

## The study

- **10 abstention rules:** maximum softmax probability (MSP), entropy, temperature scaling, MC dropout, a 5-member deep ensemble, 2 Deep Gamblers models with an explicit "abstain" output, split conformal prediction, and the gamblers' native abstain decision.
- **21 ResNet-18s** across 3 seeds on EuroSAT RGB, with a 16.2K / 5.4K / 5.4K train / validation / test split.
- **12 corruptions:** noise, blur, brightness, and cloud, each at 3 severities.
- **Statistics:** paired bootstrap with a Bonferroni correction across 78 comparisons, and 34 tests.

## What I found

- **On clean data, abstention works.** Base accuracy is 98.1%. Keeping only the 90% most confident images drops MSP's error from 1.91% to 0.27%, an 86% relative reduction.
- **More noise led to less abstention.** As noise increased, abstention fell from 38.5% to 10.1% while accuracy hit 12.7%. The model collapsed onto predicting "Residential", with 0.98 mean confidence on its mistakes, so it was confidently wrong instead of unsure.
- **Conformal prediction failed silently.** Its set coverage fell from 98.25% to 13.1% without flagging anything.
- **The explicit "abstain" output was almost never used.**
- **The best clean method isn't the best under shift.** The ensemble wins on clean data and under cloud, but does worse under heavy noise and blur.
