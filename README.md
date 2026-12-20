# ML-Capstone-Project: Student Performance (Mathematics & Portuguese)

Machine-learning capstone using the **UCI Student Performance** dataset (two files: `student-mat.csv`, `student-por.csv`).
The same code analyses both datasets with three models:

| Task | Model | Target |
|---|---|---|
| Regression | Linear Regression | final grade `G3` |
| Classification | Decision Tree (balanced class weights) | Pass (G3 >= 10) / Fail |
| Clustering | K-Means (Elbow + Silhouette) | none (unsupervised) |

`G1` and `G2` (earlier grades) are **excluded** from every model to avoid target leakage.

## Results (test set, random_state = 42)
| | Mathematics | Portuguese |
|---|---|---|
| Regression RMSE / R2 | 4.677 / -0.089 | 3.373 / 0.084 |
| Classification Accuracy / F1 | 0.633 / 0.734 | 0.708 / 0.814 |
| Clustering silhouette (K=3) | 0.045 | 0.052 |

See **[project_report.pdf](project_report.pdf)** for all charts, tables and discussion.

## Folder structure
```
data/        student-mat.csv, student-por.csv (+ UCI description)
notebooks/   Student_Performance_Project.ipynb  (executed, with outputs)
results/     charts/ (PNG figures)  metrics/ (CSV tables)
build_report.py   builds project_report.pdf from results/
project_report.pdf, README.md, requirements.txt
```

## Dataset download
Source: https://archive.ics.uci.edu/dataset/320/student+performance (Cortez & Silva, 2008).
The CSV files are already in `data/`. If missing, the notebook downloads them from UCI automatically.

## How to run
**Google Colab:** upload `notebooks/Student_Performance_Project.ipynb` at https://colab.research.google.com (File > Upload notebook), then Runtime > Run all.
To get the shareable link: Share > General access > "Anyone with the link" > Viewer > Copy link.

**Locally:**
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd notebooks && jupyter notebook Student_Performance_Project.ipynb
```
**Rebuild the PDF** (from the repo root, after running the notebook; add your Colab link):
```bash
python build_report.py "https://colab.research.google.com/drive/YOUR_ID"
```

## Publish to GitHub
```bash
git init && git add . && git commit -m "ML Capstone Project"
git branch -M main
git remote add origin https://github.com/<your-username>/ML-Capstone-Project.git
git push -u origin main
```
(Create an empty public repository named `ML-Capstone-Project` on github.com first.)
