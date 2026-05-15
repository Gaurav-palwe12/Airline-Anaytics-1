# ✈️ Airline Operations Analytics & Prediction System

A comprehensive, production-grade Streamlit dashboard for visualizing airline operations, delays, predictive clustering, and neural network performance.

## 🌟 Features
- **Executive Dashboard:** Live KPIs, flight status distributions, and AI-generated insights.
- **Data Analytics:** Pearson correlations, distributions, and missing value analysis.
- **Association Rule Mining:** Apriori and FP-Growth rule exploration with Lift/Support metrics.
- **Classification Models:** Performance comparison of Logistic Regression, Decision Trees, Random Forest, and SVM.
- **Clustering:** K-Means and Hierarchical clustering with 3D PCA visualization.
- **ANN Predictor:** Neural network training history, loss curves, and predictive metrics.
- **Business Analytics:** High-risk route scoring and aircraft inefficiency analysis.

## 🚀 Running Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   streamlit run app.py
   ```

## 📂 Project Structure
- `app.py`: Main entry point for the Streamlit dashboard.
- `pages_modules/`: Contains the logic for the 8 individual dashboard tabs.
- `utils/`: Data loaders, shared UI styling (glassmorphism), and dark-themed Plotly charts.
- `Results/`: The preprocessed data and machine learning output CSVs.

## 🛠️ Built With
- [Streamlit](https://streamlit.io/)
- [Plotly](https://plotly.com/python/)
- [Pandas](https://pandas.pydata.org/)
- [Scikit-learn](https://scikit-learn.org/)
