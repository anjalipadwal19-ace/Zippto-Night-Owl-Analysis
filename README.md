# Zippto Night Owl — Data Analyst (Gen AI) Project

## Executive summary
The current midnight–04:00 IST model is not contribution-positive: **₹−25.62 per night order** versus **₹94.88 per day order**, after discounts, linked refunds, rider, packaging and allocated night-store costs. Free delivery increases night order frequency by **14.85%**, but reduces contribution per assigned user. The recommendation is to stop blanket free delivery and retain only a targeted, price-tested pilot.

## Project contents
- `data/`: supplied source ZIP, cleaned compressed delivered-order data used by the dashboard, and experiment assignment.
- `notebooks/Zippto_Night_Owl_Analysis.ipynb`: Google Colab notebook covering cleaning, all 12 questions, unit economics, experiment analysis, bonus analysis and reproducible exports.
- `sql/answers.sql`: DuckDB queries for the 12 questions and city/hour-band economics.
- `dashboard/app.py`: Streamlit dashboard with a dark/light appearance switch, city/hour-band/week/experiment filters, the 12-question answer table, data-quality audit, KPIs, charts, order-level drill-down, CSV downloads and a session-persistent Ask the Data chat interface.
- `outputs/`: 12-answer table, data-quality audit, city/hour unit economics, experiment metrics and user-level inference (including 5,000-resample AOV bootstrap), weekly novelty trend, four-week forecast, daytime cohort comparison, randomization balance check, CFO memo and final report.
- `reports/`: final report, CFO memo and supporting charts.

## Verification status
- The notebook was executed end-to-end against the included source dataset in a local test environment after adapting only the Colab upload step to use the same ZIP file path. The submitted notebook retains the normal Colab upload flow.
- Python syntax compilation passed for `dashboard/app.py`.
- A Streamlit Community Cloud URL was previously shared for this project: https://zippto-night-owl-analysis-ez23bnsdpnhfo3pwtaeyjp.streamlit.app/. This build does not verify that live deployment or its current code version. After pushing these updates to the connected GitHub repository, confirm that Streamlit redeploys and test the live URL. The Ask the Data interface is a transparent rule-based assistant with session chat history, not an external LLM integration.
- GitHub repository creation and public report-link publication require your own account and must be completed by you.

## Run the analysis in Google Colab
1. Open `notebooks/Zippto_Night_Owl_Analysis.ipynb` in Google Colab.
2. Choose **Runtime → Run all**.
3. When prompted, upload `data/source_dataset.zip`.
4. The notebook creates the analysis outputs and refreshes the compressed dashboard dataset. Review the printed audit counts and results.

## Run the dashboard locally
From the repository root:
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Deploy the dashboard
1. Push this repository to GitHub.
2. Open Streamlit Community Cloud and connect the repository.
3. Set the app file to `dashboard/app.py` and deploy.
4. Open the generated public URL in a private/incognito browser and test every filter, KPI, chart, drill-down and CSV download.
5. Add the live dashboard URL to this README and your assessment submission.

## Run SQL
The SQL uses DuckDB. Extract `data/source_dataset.zip` into `data/raw/`, then create the tables using the setup statements at the top of `sql/answers.sql`. The cleaned compressed CSV is also included under `data/` for reproducible analysis.

## Key definitions and methodology
- Night = 00:00 inclusive to 04:00 exclusive, IST.
- Since launch = `created_at_ist >= 2026-09-28 00:00`.
- The 12 business questions use delivered orders only.
- Refunds are negative transactions linked to the original delivered order using the `-R` suffix.
- Contribution = 22% × (GMV − discount + linked refund GMV) + delivery fee − rider cost − packaging cost − allocated night-store cost.
- Night store fixed cost accrues for every night-enabled store for every calendar night from launch through the raw dataset end date (57 nights), including store-nights with zero orders.
- Experiment metrics use all assigned users, including zero-order users, for intention-to-treat conversion/frequency/margin comparisons. AOV is conditional on purchasers and should be interpreted as such.

## AI use and validation
AI assisted with code/query drafts and document structure. Generated work was checked against the supplied source data and the reproducible analysis outputs. The experiment inference now includes a 5,000-resample user-level bootstrap for overall and night order-weighted AOV; daytime cohort results and city-balance checks are exported. One preliminary store-cost calculation used 56 rather than 57 nights; it was corrected after checking the raw dataset's final local date. The final report documents this correction and the remaining limitations.

## Before submitting
- Create the public GitHub repository and upload the contents of this folder.
- Check whether the assessment permits public redistribution of the supplied raw and cleaned data. If not, remove those data files from the public repository and explain how the evaluator can obtain the supplied dataset.
- Deploy and test the live dashboard.
- Publish the final report PDF and provide its public link.
- Practise explaining data cleaning, the contribution-margin formula, experiment uncertainty and the AI/code error you corrected.


## Submission links (complete after publishing)
- Public GitHub repository: **PENDING — add the existing repository URL; push this updated project folder.**
- Existing Streamlit dashboard URL (previously shared): https://zippto-night-owl-analysis-ez23bnsdpnhfo3pwtaeyjp.streamlit.app/ — **redeploy and test after pushing these updates.**
- Public final report: **PENDING — publish `reports/Zippto_Night_Owl_Final_Report.pdf` and add its public URL.**

## Final local validation
The analysis notebook was executed end-to-end locally against the included source dataset after adapting only the Colab upload step. The 57-night fixed-cost allocation reconciles to ₹20,97,600. The updated experiment inference includes overall and night order-weighted AOV bootstrap intervals; daytime cohort results and city-balance checks are exported. The dashboard source passes Python syntax compilation. The CFO memo remains a one-page PDF. Pushing the updated files, confirming the existing Streamlit deployment has refreshed, live URL testing and report hosting are owner-controlled steps and are not represented as completed.
