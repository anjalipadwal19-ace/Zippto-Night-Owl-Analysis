# Final submission checklist

## Included and locally validated
- [x] Raw data-quality audit with counts and cleaning decisions.
- [x] IST timestamp normalization, canonical city mapping, deduplication and test-order exclusion.
- [x] Refund linkage and 57-night night-store fixed-cost allocation, including zero-order store-nights.
- [x] All 12 business answers and their query/method descriptions.
- [x] City/hour contribution economics.
- [x] Experiment randomization check, conversion, frequency, AOV, contribution, confidence intervals, p-values and weekly novelty trend.
- [x] AOV ratio-of-sums user-level bootstrap (5,000 resamples per arm).
- [x] Four-week directional forecast and daytime behaviour by night-user cohort.
- [x] CFO one-page memo and final report.
- [x] Streamlit dashboard source with required filters, drill-down, exports and session-persistent Ask the Data interface.
- [x] Notebook executed locally against the bundled source data; source code syntax checked.

## Owner actions required before the submission is fully public
1. Open your existing public GitHub repository and push the updated contents of this project folder.
2. Confirm the assessment/data terms allow public redistribution of `data/source_dataset.zip` and the cleaned customer/order-level file. If not, remove restricted data from the public repository and provide the evaluator the permitted access method.
3. Push the updates to the GitHub repository connected to the previously shared Streamlit app (`https://zippto-night-owl-analysis-ez23bnsdpnhfo3pwtaeyjp.streamlit.app/`) and confirm that it redeploys the updated `dashboard/app.py`.
4. Open the existing dashboard URL in a private/incognito browser and test all filters, tabs, chat questions, drill-down and CSV downloads. The URL was supplied previously but was not live-tested in this build.
5. Publish `reports/Zippto_Night_Owl_Final_Report.pdf` at a public link.
6. Add the actual GitHub, live dashboard and report URLs to the README and assessment form.

**Important:** These account-controlled publication steps cannot be completed or verified from this local project bundle. Do not mark the submission as publicly deployed until the links work.
