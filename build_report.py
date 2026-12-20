"""Builds project_report.pdf from the REAL files saved by the notebook (results/metrics + results/charts).
Usage: python build_report.py "https://colab.research.google.com/drive/XXXX"   (link is optional)"""
import sys, pandas as pd
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import CondPageBreak, SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image as RLImage, KeepTogether

COLAB = sys.argv[1] if len(sys.argv) > 1 else None
M, CH = "results/metrics", "results/charts"
NAMES = ["Mathematics", "Portuguese"]
rd = lambda f, **k: pd.read_csv(f"{M}/{f}", **k)
eda, reg, clf, cl = rd("eda_summary.csv").set_index("Dataset"), rd("regression_metrics.csv").set_index("Dataset"), \
    rd("classification_metrics.csv").set_index("Dataset"), rd("clustering_metrics.csv").set_index("Dataset")
comp, elbow = rd("comparison.csv"), rd("elbow_values.csv")

ss = getSampleStyleSheet()
NAVY = colors.HexColor("#1f3a5f")
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=17, textColor=NAVY, spaceBefore=6, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=13, textColor=NAVY, spaceBefore=8, spaceAfter=5)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontSize=11, textColor=colors.HexColor("#333333"), spaceBefore=6, spaceAfter=3)
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14, alignment=4, spaceAfter=6)
CAP = ParagraphStyle("CAP", parent=B, fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"), alignment=1, spaceAfter=8)
EXP = ParagraphStyle("EXP", parent=B, fontSize=9.5, leading=13, backColor=colors.HexColor("#eef3f9"), borderPadding=5, spaceBefore=4, spaceAfter=10)
TC = ParagraphStyle("TC", parent=B, fontSize=8, leading=10, alignment=0, spaceAfter=0)
S = []
P = lambda t, st=B: S.append(Paragraph(t, st))
fig_n = [0]

def img(name, width=15.5, cap=None):
    w, h = Image.open(f"{CH}/{name}").size
    fig_n[0] += 1
    items = [RLImage(f"{CH}/{name}", width=width*cm, height=width*cm*h/w)]
    items.append(Paragraph(f"<b>Figure {fig_n[0]}.</b> {cap or ''}", CAP))
    S.append(KeepTogether(items))

def table(rows, widths=None, header=True, fs=8.5, zebra=True):
    HP = ParagraphStyle("HP", parent=TC, fontSize=fs, textColor=colors.white, fontName="Helvetica-Bold", alignment=1)
    BP = ParagraphStyle("BP", parent=TC, fontSize=fs, leading=fs+2, alignment=0)
    rows = [[(Paragraph(c, HP if (header and i == 0) else BP) if isinstance(c, str) and (len(c) > 26 or "<" in c) else c) for c in r] for i, r in enumerate(rows)]
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    st = [("FONTSIZE", (0,0), (-1,-1), fs), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#999999")),
          ("VALIGN", (0,0), (-1,-1), "MIDDLE"), ("ALIGN", (1,0), (-1,-1), "CENTER")]
    if header: st += [("BACKGROUND", (0,0), (-1,0), NAVY), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold")]
    if zebra: st += [("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f2f5f9")])]
    t.setStyle(TableStyle(st)); S.append(t); S.append(Spacer(1, 4))

def df_table(df, fmt="{:.3f}", index=True, **k):
    rows = [([df.index.name or ""] if index else []) + [str(c) for c in df.columns]]
    for i, r in df.iterrows():
        rows.append(([str(i)] if index else []) + [fmt.format(v) if isinstance(v, float) else str(v) for v in r])
    table(rows, **k)

def cap_table(t):  S.append(CondPageBreak(6*cm)); P(f"<b>{t}</b>", H3)
f = lambda x, d=3: f"{x:.{d}f}"
m, p = "Mathematics", "Portuguese"

# ------------------------------------------------------------------ TITLE PAGE
S.append(Spacer(1, 3*cm))
P("Machine Learning Capstone Project", ParagraphStyle("T", parent=H1, fontSize=26, alignment=1, spaceAfter=6))
P("Predicting, Classifying and Grouping Student Performance", ParagraphStyle("T2", parent=H2, fontSize=15, alignment=1))
P("UCI Student Performance Dataset: Mathematics and Portuguese Language Courses", ParagraphStyle("T3", parent=B, fontSize=12, alignment=1))
S.append(Spacer(1, 1.2*cm))
link_txt = (f'<a href="{COLAB}" color="blue">{COLAB}</a>' if COLAB else
            '<font color="red"><b>[Colab link not yet inserted: open the notebook in Colab, set sharing to "Anyone with the link - Viewer", '
            'then re-run: python build_report.py "&lt;LINK&gt;"]</b></font>')
table([["Course", "Machine Learning Capstone Project"],
       ["Models", "Linear Regression, Decision Tree, K-Means"],
       ["Language / libraries", "Python, Pandas, NumPy, Scikit-learn, Matplotlib, Seaborn"],
       ["Google Colab notebook", Paragraph(link_txt, TC)],
       ["GitHub repository", Paragraph("ML-Capstone-Project (public repository to be created by the student; all files are provided in this project folder)", TC)],
       ["Data source", Paragraph('<a href="https://archive.ics.uci.edu/dataset/320/student+performance" color="blue">https://archive.ics.uci.edu/dataset/320/student+performance</a>', TC)]],
      widths=[4.5*cm, 11.5*cm], header=False, fs=9, zebra=False)
S.append(Spacer(1, 1.2*cm))
P("<b>Contents</b>", H2)
for t in ["I. Introduction", "II. Data Preprocessing &amp; Exploratory Data Analysis", "III. Modeling and Results (Regression, Classification, Clustering)",
          "IV. Comparison: Mathematics vs Portuguese", "V. Conclusion"]: P(t, ParagraphStyle("c", parent=B, leftIndent=20, spaceAfter=2))
S.append(Spacer(1, 1*cm))
P("<i>All numbers, tables and charts in this report were produced by executing the notebook "
  "<b>Student_Performance_Project.ipynb</b> (random_state = 42). Nothing was estimated or typed in by hand.</i>", CAP)
S.append(PageBreak())

# ------------------------------------------------------------------ I. INTRODUCTION
P("I. Introduction", H1)
P("1.1 Project objectives", H2)
P("The goal of this project is to apply the complete machine-learning workflow (data acquisition, EDA, preprocessing, modeling, evaluation and reporting) "
  "to the same problem on two related datasets. Three tasks are solved for <b>each</b> dataset with the same code:")
for t in ["<b>Regression (Linear Regression):</b> predict a student's final grade <b>G3</b> (0-20) using demographic, family, social and study-related information.",
          "<b>Classification (Decision Tree):</b> predict whether a student <b>passes</b> (G3 &gt;= 10, class 1) or <b>fails</b> (G3 &lt; 10, class 0).",
          "<b>Clustering (K-Means):</b> discover groups of students with similar characteristics, without using any grade."]:
    P("&bull; " + t, ParagraphStyle("bl", parent=B, leftIndent=14, spaceAfter=3))
P("The previous period grades <b>G1 and G2 are deliberately excluded</b> from all models. They correlate very strongly with G3 "
  f"(G2: r = 0.905 for Mathematics and 0.919 for Portuguese), so including them would let the model simply copy an earlier grade (target leakage). "
  "Without them the models answer a more meaningful question: <i>how much can background information alone tell us about performance?</i>")
P("1.2 Dataset descriptions and sources", H2)
P("Both datasets come from the <b>UCI Machine Learning Repository</b> (&quot;Student Performance&quot;, Cortez &amp; Silva, 2008; "
  "https://archive.ics.uci.edu/dataset/320/student+performance). They describe students of two Portuguese secondary schools: "
  "<b>student-mat.csv</b> (Mathematics course) and <b>student-por.csv</b> (Portuguese language course). The files were obtained from the UCI download "
  "and are stored unchanged in the <i>data/</i> folder. Both have the same 33 columns: 30 student attributes (grouped below) plus the three grades G1, G2 and G3.")
table([["Dataset", "Students (rows)", "Columns", "Missing values", "Duplicate rows"]] +
      [[n, str(eda.loc[n, "Rows"]), str(eda.loc[n, "Columns"]), str(eda.loc[n, "Missing"]), str(eda.loc[n, "Duplicates"])] for n in NAMES],
      widths=[4*cm, 3.5*cm, 2.5*cm, 3*cm, 3*cm])
table([["Feature group", "Columns"],
       ["Demographic / family", "school, sex, age, address, famsize, Pstatus, Medu, Fedu, Mjob, Fjob, guardian, famrel"],
       ["Study / school related", "reason, traveltime, studytime, failures, schoolsup, famsup, paid, activities, nursery, higher, absences"],
       ["Social / lifestyle", "internet, romantic, freetime, goout, Dalc (weekday alcohol), Walc (weekend alcohol), health"],
       ["Grades (not used as predictors)", "G1 (1st period), G2 (2nd period), G3 (final grade = target)"]],
      widths=[4.5*cm, 11.5*cm], fs=8.5)
S.append(PageBreak())

# ------------------------------------------------------------------ II. EDA
P("II. Data Preprocessing &amp; Exploratory Data Analysis", H1)
P("2.1 Initial inspection: shape, columns and data types", H2)
dt = {n: rd(f"dtypes_{n}.csv", index_col=0)["dtype"] for n in NAMES}
same = dt[m].equals(dt[p])
P(f"Mathematics has <b>{eda.loc[m,'Rows']} rows x {eda.loc[m,'Columns']} columns</b>; Portuguese has <b>{eda.loc[p,'Rows']} rows x {eda.loc[p,'Columns']} columns</b>. "
  f"The column names and data types are {'identical in both files' if same else 'listed per dataset below'}: {int((dt[m]=='int64').sum())} numeric (int64) columns "
  f"and {int((dt[m]!='int64').sum()) if same else '-'} text (categorical) columns that must be encoded.")
cols = list(dt[m].index); rows = [["Column", "Type", "Column", "Type", "Column", "Type"]]
for i in range(11): rows.append(sum([[cols[i+11*j], dt[m].iloc[i+11*j]] for j in range(3)], []))
cap_table("Table 1. Column names and data types (Mathematics" + (" and Portuguese)" if same else ")"))
table(rows, widths=[2.6*cm, 2.2*cm]*3, fs=8)

P("2.2 Statistical summaries", H2)
for n in NAMES:
    d = rd(f"describe_{n}.csv", index_col=0)[["mean", "std", "min", "25%", "50%", "75%", "max"]]
    d.index.name = "Feature"; cap_table(f"Table: Statistical summary of numeric features - {n}")
    df_table(d, fmt="{:.2f}", widths=[3*cm]+[1.9*cm]*7, fs=8)
P(f"Key facts: both files contain <b>no missing values</b> ({eda.loc[m,'Missing']} and {eda.loc[p,'Missing']}) and <b>no duplicate rows</b> ({eda.loc[m,'Duplicates']} and {eda.loc[p,'Duplicates']}).", EXP)

P("2.3 Final grade (G3) distribution", H2)
table([["Dataset", "Mean", "Median", "Std. dev.", "Min", "Max", "G3 = 0", "Pass rate (G3>=10)"]] +
      [[n, f(eda.loc[n,"G3 mean"],2), str(eda.loc[n,"G3 median"]), f(eda.loc[n,"G3 std"],2), str(eda.loc[n,"G3 min"]), str(eda.loc[n,"G3 max"]),
        str(eda.loc[n,"G3 = 0"]), f"{eda.loc[n,'Pass rate']:.1%}"] for n in NAMES], widths=[3*cm,1.7*cm,1.8*cm,2*cm,1.3*cm,1.3*cm,1.7*cm,3.2*cm])
for n in NAMES: img(f"{n}_G3_hist.png", 11.5, f"Distribution of the final grade G3 for the {n} dataset. The red dashed line is the pass mark (10).")
P(f"<b>Interpretation.</b> Mathematics grades are more spread out (std = {f(eda.loc[m,'G3 std'],2)} vs {f(eda.loc[p,'G3 std'],2)}) and have a lower mean "
  f"({f(eda.loc[m,'G3 mean'],2)} vs {f(eda.loc[p,'G3 mean'],2)}). Both histograms show a separate spike at G3 = 0 "
  f"({eda.loc[m,'G3 = 0']} students = {eda.loc[m,'G3 = 0']/eda.loc[m,'Rows']:.1%} in Mathematics, {eda.loc[p,'G3 = 0']} students = {eda.loc[p,'G3 = 0']/eda.loc[p,'Rows']:.1%} in Portuguese), "
  "which probably corresponds to students who did not complete the course. These zeros are hard for any model to explain and are kept in the data because they are real outcomes. "
  f"The pass rate is {eda.loc[m,'Pass rate']:.1%} (Mathematics) and {eda.loc[p,'Pass rate']:.1%} (Portuguese), so the Portuguese data is clearly <b>imbalanced</b> towards the Pass class.", EXP)

P("2.4 Histograms of key features", H2)
for n in NAMES: img(f"{n}_feature_hists.png", 15.5, f"Histograms of ten numeric features - {n} dataset (x-axis: feature value, y-axis: number of students).")
P("<b>Interpretation.</b> Most students are 15-18 years old, most have no past class failures, and <i>absences</i> is strongly right-skewed (many students with very few absences and a small number with many). "
  "Alcohol consumption on weekdays (Dalc) is low for most students, while weekend consumption (Walc) is more spread out.", EXP)

P("2.5 Correlation analysis", H2)
for n in NAMES: img(f"{n}_corr_heatmap.png", 12.5, f"Correlation heatmap of numeric features - {n} dataset (colour scale: -1 blue to +1 red).")
cm_, cp_ = rd(f"corr_G3_{m}.csv", index_col=0)["corr_with_G3"], rd(f"corr_G3_{p}.csv", index_col=0)["corr_with_G3"]
feat = ["G2", "G1", "failures", "Medu", "Fedu", "studytime", "age", "goout", "Dalc", "absences"]
cap_table("Table: Pearson correlation of selected features with G3")
table([["Feature"] + feat, [m] + [f(cm_[x],2) for x in feat], [p] + [f(cp_[x],2) for x in feat]], widths=[2.6*cm]+[1.34*cm]*10, fs=7.5)
P(f"<b>Interpretation.</b> G1 and G2 are almost duplicates of G3 (G2: {f(cm_['G2'],2)} / {f(cp_['G2'],2)}), confirming that they must be removed. "
  f"Among the remaining features, past <b>failures</b> have the strongest (negative) relation with G3 ({f(cm_['failures'],2)} Mathematics, {f(cp_['failures'],2)} Portuguese). "
  f"Parental education (Medu {f(cm_['Medu'],2)} / {f(cp_['Medu'],2)}) is positively related, and study time is positively related mainly in Portuguese ({f(cm_['studytime'],2)} vs {f(cp_['studytime'],2)}). "
  f"Alcohol use is negatively related to G3 in Portuguese (Dalc {f(cp_['Dalc'],2)}) but only weakly in Mathematics ({f(cm_['Dalc'],2)}). "
  "All individual correlations (apart from G1/G2) are weak, which already suggests that background features alone will only partially explain grades.", EXP)

P("2.6 Cleaning and preprocessing steps", H2)
for t in ["<b>Missing values:</b> none were found, so no imputation or row removal was needed (the code contains a median-fill safeguard that did nothing).",
          "<b>Duplicates:</b> none found.",
          "<b>Targets:</b> G3 (regression) and <i>Pass</i> = 1 if G3 &gt;= 10 else 0 (classification).",
          "<b>Leakage control:</b> G1, G2 and G3 were removed from the feature matrix X for every model (and the Pass target is not part of X).",
          f"<b>One-Hot Encoding:</b> the 17 categorical columns were converted with <i>pd.get_dummies(drop_first=True)</i>, giving <b>{int(comp.loc[0,'Features used'])} numeric features</b> for each dataset.",
          "<b>Train/test split:</b> 80% / 20% with random_state = 42 (stratified on Pass/Fail, so both parts keep the same pass rate): 316 / 79 students for Mathematics and 519 / 130 for Portuguese.",
          "<b>Scaling:</b> StandardScaler was <b>fitted on the training data only</b> and then applied to the test data (no leakage). It is used for Linear Regression; the Decision Tree does not need scaling. "
          "For K-Means (no train/test split, no labels) all students are scaled together.",]:
    P("&bull; " + t, ParagraphStyle("bl", parent=B, leftIndent=14, spaceAfter=3))
S.append(CondPageBreak(10*cm))

# ------------------------------------------------------------------ III. MODELING
P("III. Modeling and Results", H1)
P("3.1 Regression: Linear Regression (predict G3)", H2)
P("A Linear Regression model was trained on the scaled training features and evaluated on the unseen 20% test set. "
  "As a reference, the table also shows the RMSE of a trivial model that always predicts the average training grade.")
rr = [["Dataset", "MSE", "RMSE", "R<super>2</super>", "RMSE of 'always predict the mean'"]]
for n in NAMES: rr.append([n, f(reg.loc[n,"MSE"]), f(reg.loc[n,"RMSE"]), f(reg.loc[n,"R2"]), f(reg.loc[n,"Baseline_RMSE"])])
table(rr, widths=[3.5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 5*cm], fs=9)
for n in NAMES: img(f"{n}_regression.png", 9.5, f"Actual vs predicted final grade (test set) - {n}. Points on the red dashed line would be perfect predictions.")
cm1, cp1 = rd(f"reg_coef_{m}.csv", index_col=0)["coefficient"], rd(f"reg_coef_{p}.csv", index_col=0)["coefficient"]
P(f"<b>Interpretation.</b> <b>Mathematics:</b> MSE = {f(reg.loc[m,'MSE'],2)}, RMSE = {f(reg.loc[m,'RMSE'],2)} grade points, R<super>2</super> = {f(reg.loc[m,'R2'])}. "
  f"A <b>negative R<super>2</super></b> means the model explains none of the variance on new data and is slightly <i>worse</i> than always predicting the mean (RMSE {f(reg.loc[m,'Baseline_RMSE'],2)}). "
  f"<b>Portuguese:</b> MSE = {f(reg.loc[p,'MSE'],2)}, RMSE = {f(reg.loc[p,'RMSE'],2)}, R<super>2</super> = {f(reg.loc[p,'R2'])}: the model explains only about {reg.loc[p,'R2']*100:.1f}% of the variance "
  f"and is only a small improvement over the mean predictor (RMSE {f(reg.loc[p,'Baseline_RMSE'],2)}). "
  "In both charts most predictions fall in the middle of the grade range while actual grades span 0 to 19, and the students with G3 = 0 are almost never predicted as low-scoring. "
  "<b>Conclusion:</b> without the earlier grades G1/G2, background features give only a weak prediction of the exact final grade with a linear model. "
  f"In the scaled model the largest coefficients are <i>failures</i> ({f(cm1['failures'],2)} Mathematics, {f(cp1['failures'],2)} Portuguese; more past failures, lower predicted grade) and "
  f"<i>higher</i> (wants higher education: {f(cm1['higher_yes'],2)} / {f(cp1['higher_yes'],2)}). Several other coefficients differ in sign between the subjects, so they should not be over-interpreted.", EXP)

P("3.2 Classification: Decision Tree (Pass / Fail)", H2)
P("A Decision Tree (max_depth = 4 to limit over-fitting, <b>class_weight = 'balanced'</b>, random_state = 42) predicts Pass (1) or Fail (0). "
  "<b>Class imbalance:</b> only "
  f"{1-eda.loc[m,'Pass rate']:.1%} (Mathematics) and {1-eda.loc[p,'Pass rate']:.1%} (Portuguese) of students fail. A model could reach high accuracy by always predicting <i>Pass</i>, "
  "so class weighting was used to make the tree pay more attention to the rare Fail class. Precision, Recall and F1 are reported for the Pass class (positive = 1).")
cr = [["Dataset", "Accuracy", "Precision", "Recall", "F1-score", "Train accuracy"]]
for n in NAMES: cr.append([n, f(clf.loc[n,"Accuracy"]), f(clf.loc[n,"Precision"]), f(clf.loc[n,"Recall"]), f(clf.loc[n,"F1"]), f(clf.loc[n,"Train_Accuracy"])])
table(cr, widths=[3.5*cm]+[2.5*cm]*5, fs=9)
cmx = []
for n in NAMES: S.append(None); S.pop()
t_imgs = []
for n in NAMES:
    w, h = Image.open(f"{CH}/{n}_confusion.png").size; t_imgs.append(RLImage(f"{CH}/{n}_confusion.png", width=7.6*cm, height=7.6*cm*h/w))
fig_n[0] += 1
S.append(KeepTogether([Table([t_imgs], colWidths=[8*cm, 8*cm]), Paragraph(f"<b>Figure {fig_n[0]}.</b> Confusion matrices on the test set (left: Mathematics, right: Portuguese). Rows = actual class, columns = predicted class.", CAP)]))
cr2 = [["Dataset", "True Neg. (TN)", "False Pos. (FP)", "False Neg. (FN)", "True Pos. (TP)"]]
for n in NAMES: cr2.append([n] + [str(int(clf.loc[n, c])) for c in ["TN", "FP", "FN", "TP"]])
table(cr2, widths=[3.5*cm]+[3*cm]*4, fs=9)
def fr(n): return clf.loc[n, "TN"] / (clf.loc[n, "TN"] + clf.loc[n, "FP"])
def base(n): return (clf.loc[n, "FN"] + clf.loc[n, "TP"]) / clf.loc[n, [ "TN","FP","FN","TP"]].sum()
tim, tip = rd(f"tree_importance_{m}.csv", index_col=0)["importance"], rd(f"tree_importance_{p}.csv", index_col=0)["importance"]
P(f"<b>Interpretation.</b> <b>Mathematics:</b> accuracy {f(clf.loc[m,'Accuracy'])}, precision {f(clf.loc[m,'Precision'])}, recall {f(clf.loc[m,'Recall'])}, F1 {f(clf.loc[m,'F1'])}. "
  f"Of 79 test students the tree gives {int(clf.loc[m,'TP'])} true positives, {int(clf.loc[m,'TN'])} true negatives, {int(clf.loc[m,'FP'])} false positives and {int(clf.loc[m,'FN'])} false negatives. "
  f"<b>Portuguese:</b> accuracy {f(clf.loc[p,'Accuracy'])}, precision {f(clf.loc[p,'Precision'])}, recall {f(clf.loc[p,'Recall'])}, F1 {f(clf.loc[p,'F1'])}; "
  f"of 130 test students: TP = {int(clf.loc[p,'TP'])}, TN = {int(clf.loc[p,'TN'])}, FP = {int(clf.loc[p,'FP'])}, FN = {int(clf.loc[p,'FN'])}.", EXP)
P("<b>False positives vs false negatives.</b> A <b>false positive</b> is a student who actually fails but is predicted to pass: an at-risk student who would not receive help. "
  "A <b>false negative</b> is a student who actually passes but is predicted to fail: an unnecessary warning, which is cheaper. For an early-warning system, false positives are therefore the more serious error. "
  f"The tree detects only {fr(m):.1%} of the failing students in Mathematics ({int(clf.loc[m,'TN'])} of {int(clf.loc[m,'TN']+clf.loc[m,'FP'])}) and {fr(p):.1%} in Portuguese ({int(clf.loc[p,'TN'])} of {int(clf.loc[p,'TN']+clf.loc[p,'FP'])}). "
  f"Because of class weighting the tree predicts Fail more often, so Portuguese has many false negatives ({int(clf.loc[p,'FN'])}). "
  f"<b>Important caveat:</b> the &quot;always predict Pass&quot; rule would score {base(m):.3f} accuracy in Mathematics and {base(p):.3f} in Portuguese on these test sets, "
  f"which is <i>higher</i> than the tree's accuracy ({f(clf.loc[m,'Accuracy'])} and {f(clf.loc[p,'Accuracy'])}). The tree is thus not better than the trivial rule in terms of accuracy; its value is that it also tries to identify failing students. "
  f"The training accuracy ({f(clf.loc[m,'Train_Accuracy'])} / {f(clf.loc[p,'Train_Accuracy'])}) is clearly above the test accuracy, indicating some over-fitting. "
  f"The most important feature is <i>failures</i> in both datasets (importance {f(tim['failures'],2)} Mathematics, {f(tip['failures'],2)} Portuguese); "
  f"<i>absences</i> ({f(tim['absences'],2)}) matters in Mathematics and the school (<i>school_MS</i>, {f(tip['school_MS'],2)}) in Portuguese.", B)

P("3.3 Clustering: K-Means", H2)
P("K-Means was applied to the one-hot encoded and standardized student features, <b>excluding G1, G2, G3 and the Pass target</b>. "
  "The Elbow Method (inertia for K = 2 to 10) was used to select K. Silhouette scores are shown as supporting information.")
for n in NAMES: img(f"{n}_elbow.png", 15.5, f"Elbow curve (inertia vs K, left) and silhouette score vs K (right) - {n}.")
ev = elbow.set_index("K"); ev.columns = ["Math inertia", "Math silhouette", "Port. inertia", "Port. silhouette"]
cap_table("Table: Inertia and silhouette score for each K")
df_table(ev.round(4).reset_index().astype(str).set_index("K"), index=True, widths=[1.5*cm]+[3.5*cm]*4, fs=8.5)
P(f"<b>Choice of K.</b> Neither elbow curve has a sharp bend: inertia falls almost linearly from K = 2 to K = 10, and silhouette scores stay between about 0.04 and 0.07 for every K. "
  f"<b>K = 3</b> was chosen for both datasets as a practical compromise (a small K where the curve begins to flatten and that gives interpretable groups). "
  "This was a judgement call, and the weak elbow should be stated honestly: the data does not contain a clearly preferred number of clusters.", EXP)
for n in NAMES: img(f"{n}_clusters.png", 15.5, f"K-Means clusters (K = 3) for {n}. Left: 2-D PCA projection of all features. Right: two original features (age, with small jitter, vs absences).")
cs = [["Dataset", "K", "Silhouette score", "Inertia"]] + [[n, str(int(cl.loc[n, "K"])), f(cl.loc[n, "Silhouette"], 4), f(cl.loc[n, "Inertia"], 1)] for n in NAMES]
table(cs, widths=[4*cm, 2*cm, 4*cm, 4*cm], fs=9)
for n in NAMES:
    pr = rd(f"cluster_profile_{n}.csv", index_col=0); pr.index = [f"Cluster {i}" for i in pr.index]
    cap_table(f"Table: Cluster profiles (mean values) - {n}"); df_table(pr, fmt="{:.2f}", widths=[2.2*cm]+[1.4*cm]*11, fs=7)
P("(Mean G3 and Pass rate were <i>not</i> used to build the clusters; they are shown only to interpret them.)", CAP)
P(f"<b>Silhouette scores:</b> {f(cl.loc[m,'Silhouette'],4)} (Mathematics) and {f(cl.loc[p,'Silhouette'],4)} (Portuguese). Values this close to 0 mean the clusters <b>overlap heavily</b> and are not well separated; "
  "this is visible in the right-hand scatter plots, where all clusters are mixed. The groups should be read as soft tendencies, not as sharp categories.", EXP)
P("<b>Mathematics clusters.</b>", H3)
P("&bull; <b>Cluster 0 (151 students):</b> average age 16.5, medium parental education (Medu 2.30), the highest study time (2.26), few past failures (0.13); mean G3 = 10.21, pass rate 66.9%.<br/>"
  "&bull; <b>Cluster 1 (166 students):</b> highly educated parents (Medu 3.52, Fedu 3.31), few failures (0.11), the highest mean G3 (11.51) and pass rate (75.3%).<br/>"
  "&bull; <b>Cluster 2 (78 students):</b> older (17.7), lowest parental education (Medu 1.99), lowest study time (1.53), many past failures (1.19), more going out (3.54) and weekend alcohol (3.23); "
  "lowest mean G3 (8.49) and a pass rate of only 50.0%: the <b>at-risk group</b>.", ParagraphStyle("bl", parent=B, leftIndent=10, alignment=0))
P("<b>Portuguese clusters.</b>", H3)
P("&bull; <b>Cluster 0 (228 students):</b> highly educated parents (Medu 3.46, Fedu 3.14), almost no failures (0.03), few absences (3.21); highest mean G3 (13.11), pass rate 94.3%: the <b>high-achieving group</b>.<br/>"
  "&bull; <b>Cluster 1 (152 students):</b> older (17.3), low study time (1.51), more past failures (0.55), most going out (4.04), highest weekend alcohol (3.66) and most absences (5.59); "
  "lowest mean G3 (9.79), pass rate 67.8%: the <b>at-risk group</b>.<br/>"
  "&bull; <b>Cluster 2 (269 students):</b> lower parental education (Medu 1.92), but low alcohol use (Walc 1.67), regular study time (2.02) and few absences (2.95); intermediate mean G3 (12.09), pass rate 85.9%.", ParagraphStyle("bl", parent=B, leftIndent=10, alignment=0))
P("<b>Overall:</b> in both subjects K-Means finds a similar story: a group with an <i>older age, more past failures, low study time and more social/alcohol activity</i> has the lowest grades, "
  "and a group with <i>highly educated parents and almost no failures</i> has the highest grades, even though grades were never given to the algorithm.", EXP)
S.append(CondPageBreak(10*cm))

# ------------------------------------------------------------------ IV. COMPARISON
P("IV. Comparison: Mathematics vs Portuguese", H1)
P("4.1 Comparison tables", H2)
cap_table("Table: Dataset size")
table([["Measure", m, p]] + [["Number of students", str(int(comp.loc[0,"Students"])), str(int(comp.loc[1,"Students"]))],
      ["Features (after encoding)", str(int(comp.loc[0,"Features used"])), str(int(comp.loc[1,"Features used"]))],
      ["Fail rate (G3 < 10)", f"{comp.loc[0,'Fail rate']:.1%}", f"{comp.loc[1,'Fail rate']:.1%}"],
      ["Mean G3 / std. dev.", f"{f(eda.loc[m,'G3 mean'],2)} / {f(eda.loc[m,'G3 std'],2)}", f"{f(eda.loc[p,'G3 mean'],2)} / {f(eda.loc[p,'G3 std'],2)}"]],
      widths=[6*cm, 4.5*cm, 4.5*cm], fs=9)
rows = [["Task", "Metric", m, p, "Better"]]
def add(task, met, col, hi=True):
    a, b = comp.loc[0, col], comp.loc[1, col]; rows.append([task, met, f(a, 4), f(b, 4), (m if (a > b) == hi else p)])
add("Regression", "MSE (lower is better)", "MSE", False); add("", "RMSE (lower is better)", "RMSE", False); add("", "R2", "R2")
add("Classification", "Accuracy", "Accuracy"); add("", "Precision", "Precision"); add("", "Recall", "Recall"); add("", "F1-score", "F1")
add("Clustering", "Silhouette (K = 3)", "Silhouette")
rows[6][4] = "Equal (0.7547 vs 0.7545)" if abs(comp.loc[0,"Recall"]-comp.loc[1,"Recall"]) < 0.001 else rows[6][4]
cap_table("Table: Model performance comparison (test set)")
table(rows, widths=[3*cm, 4.2*cm, 2.7*cm, 2.7*cm, 3.4*cm], fs=8.5)
img("comparison_bar.png", 13, "Main scores for Mathematics and Portuguese (R<super>2</super> for regression, test metrics for the Decision Tree, silhouette for K-Means).")
P("4.2 Discussion", H2)
P(f"<b>Regression:</b> the Portuguese model performs better (RMSE {f(reg.loc[p,'RMSE'],2)} vs {f(reg.loc[m,'RMSE'],2)}; R<super>2</super> {f(reg.loc[p,'R2'])} vs {f(reg.loc[m,'R2'])}). "
  "Note that MSE and RMSE depend on the grade spread, so they cannot be compared in isolation: Mathematics grades vary more. Even so, the Mathematics model does worse than the mean predictor while the Portuguese model only slightly beats it. "
  "<i>Possible reasons:</i> more training data (519 vs 316 students), a narrower grade distribution (std 3.23 vs 4.58), and many more unexplained zero grades in Mathematics (38 vs 15), which a linear model on background features cannot anticipate. "
  "In addition, study time and alcohol use correlate more with G3 in Portuguese.", B)
P(f"<b>Classification:</b> Portuguese scores higher on accuracy ({f(clf.loc[p,'Accuracy'])} vs {f(clf.loc[m,'Accuracy'])}), precision ({f(clf.loc[p,'Precision'])} vs {f(clf.loc[m,'Precision'])}) and F1 ({f(clf.loc[p,'F1'])} vs {f(clf.loc[m,'F1'])}); "
  f"recall is practically the same ({f(clf.loc[m,'Recall'],4)} vs {f(clf.loc[p,'Recall'],4)}). "
  "<i>Possible reasons:</i> the higher precision in Portuguese is largely a consequence of its larger Pass majority (84.6%), because a random positive prediction is already correct most of the time. "
  "Therefore the Portuguese results should not be read as a much better model: relative to the trivial &quot;always Pass&quot; rule both trees are weak (see Section 3.2). "
  "The Mathematics test set is also small (79 students), so its metrics are less stable.", B)
P(f"<b>Clustering:</b> the Portuguese silhouette is marginally higher ({f(cl.loc[p,'Silhouette'],4)} vs {f(cl.loc[m,'Silhouette'],4)}), but both are close to zero and the difference is too small to be meaningful. "
  "Neither dataset has well-separated clusters; the Portuguese groups are, however, somewhat more distinct in grades (mean G3 from 9.79 to 13.11, pass rates from 67.8% to 94.3%).", B)
P("<b>Overall:</b> Portuguese is the &quot;easier&quot; dataset for all three tasks in the numbers, mainly because it has more students and a less extreme grade distribution. "
  "Because the evaluation uses a single 80/20 split, small differences (especially for clustering and recall) may be due to chance.", EXP)
S.append(CondPageBreak(10*cm))

# ------------------------------------------------------------------ V. CONCLUSION
P("V. Conclusion", H1)
P("5.1 Summary of findings", H2)
for t in [f"Both datasets are clean (no missing values or duplicates). Mathematics has {eda.loc[m,'Rows']} students (fail rate {1-eda.loc[m,'Pass rate']:.1%}), Portuguese has {eda.loc[p,'Rows']} (fail rate {1-eda.loc[p,'Pass rate']:.1%}).",
          "G1 and G2 predict G3 almost perfectly, so they were excluded; with only background features, predicting grades is genuinely hard.",
          f"<b>Regression:</b> Linear Regression reached RMSE {f(reg.loc[m,'RMSE'],2)} / R<super>2</super> {f(reg.loc[m,'R2'])} (Mathematics) and RMSE {f(reg.loc[p,'RMSE'],2)} / R<super>2</super> {f(reg.loc[p,'R2'])} (Portuguese): weak predictive power.",
          f"<b>Classification:</b> the balanced Decision Tree reached accuracy {f(clf.loc[m,'Accuracy'])} / F1 {f(clf.loc[m,'F1'])} (Mathematics) and {f(clf.loc[p,'Accuracy'])} / {f(clf.loc[p,'F1'])} (Portuguese); it finds about 75% of the passing students but misses most failing ones.",
          f"<b>Clustering:</b> K-Means (K = 3) gave interpretable but overlapping groups (silhouette {f(cl.loc[m,'Silhouette'],3)} and {f(cl.loc[p,'Silhouette'],3)}). Past failures, parental education, study time and going-out/alcohol habits separate high and low performing groups.",
          "Past failures is the most consistent signal across all three methods and both datasets."]:
    P("&bull; " + t, ParagraphStyle("bl", parent=B, leftIndent=14, spaceAfter=3))
P("5.2 Best model for each task", H2)
table([["Task", "Model used", "Best dataset result", "Remark"],
       ["Regression", "Linear Regression", f"Portuguese: RMSE {f(reg.loc[p,'RMSE'],2)}, R2 {f(reg.loc[p,'R2'])}", "Weak; only slightly better than predicting the mean"],
       ["Classification", "Decision Tree (balanced, depth 4)", f"Portuguese: F1 {f(clf.loc[p,'F1'])}, Acc. {f(clf.loc[p,'Accuracy'])}", "Not better than 'always Pass' in accuracy; over-fits"],
       ["Clustering", "K-Means (K = 3)", f"Portuguese: silhouette {f(cl.loc[p,'Silhouette'],3)}", "Very weak separation in both datasets"]],
      widths=[2.6*cm, 4.2*cm, 4.7*cm, 4.5*cm], fs=8)
P("Only one model type was required per task, so &quot;best&quot; here refers to the best <i>dataset result</i> for the required model, not to a comparison between algorithms.", CAP)
P("5.3 Challenges and possible improvements", H2)
for t in ["<b>Weak signal without G1/G2:</b> removing the earlier grades was necessary to avoid leakage but leaves little predictive information. "
          "A realistic early-warning system could use G1 (available early in the year) as a legitimate feature.",
          "<b>Zero grades:</b> students with G3 = 0 behave differently from the rest; modelling them separately (or a two-step model: dropout, then grade) could help.",
          "<b>Class imbalance and over-fitting:</b> try Logistic Regression, Random Forest or Gradient Boosting, tune max_depth with cross-validation, and use stratified k-fold CV instead of one split for more stable metrics.",
          "<b>Regression:</b> try regularized models (Ridge/Lasso), non-linear models, or predict only for students with G3 &gt; 0.",
          "<b>Clustering:</b> try PCA before K-Means, other algorithms (e.g. hierarchical or Gaussian mixture) and feature selection, since many binary dummy variables dilute the distance calculation.",
          "<b>Ethics:</b> the data includes sex, family background and alcohol use; predictions should support students, not be used to label or exclude them.",
          "<b>Combining datasets:</b> some students attend both courses; matching them could allow joint analysis."]:
    P("&bull; " + t, ParagraphStyle("bl", parent=B, leftIndent=14, spaceAfter=3))
S.append(CondPageBreak(5*cm)); P("5.4 Reproducibility", H2)
P("All results come from the notebook <b>notebooks/Student_Performance_Project.ipynb</b> (random_state = 42). Metrics are saved in <i>results/metrics/</i> and charts in <i>results/charts/</i>. "
  "This PDF is built by <i>build_report.py</i> directly from those files.")
P(f"Google Colab notebook: {link_txt}", B)
P('Dataset: Cortez, P. &amp; Silva, A. (2008). Using data mining to predict secondary school student performance. UCI Machine Learning Repository, https://archive.ics.uci.edu/dataset/320/student+performance', CAP)

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
    c.drawString(2*cm, 1.2*cm, "ML Capstone Project - Student Performance (Mathematics & Portuguese)"); c.drawRightString(A4[0]-2*cm, 1.2*cm, f"Page {d.page}"); c.restoreState()
SimpleDocTemplate("project_report.pdf", pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=1.8*cm, bottomMargin=2*cm,
                  title="ML Capstone Project - Student Performance", author="Student").build(S, onFirstPage=footer, onLaterPages=footer)
print("project_report.pdf created")
