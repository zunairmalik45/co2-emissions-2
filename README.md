# CO2 Emissions Explorer

An interactive Streamlit dashboard based on the Our World in Data CO2 dataset.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install packages: `pip install -r requirements.txt`
4. Start the dashboard: `streamlit run app.py`

## Deploy publicly with Streamlit Community Cloud
1. Create a GitHub repository and upload all files/folders in this project.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Choose **Create app**, select the repository, branch, and `app.py`.
4. Deploy. Streamlit will provide a public `*.streamlit.app` URL.

Keep the `data` folder and both CSV files in the repository. Do not rename the files unless you also update `app.py`.

## Dataset
Source: Our World in Data CO2 and Greenhouse Gas Emissions:
https://github.com/owid/co2-data

## Important interpretation notes
- The dashboard covers 1990–2023 for its main comparisons.
- Missing observations remain missing, not zero.
- The 1990–2023 country comparison is an endpoint comparison.
- Cumulative emissions shown are cumulative only over 1990–2023, not the full historical period.
