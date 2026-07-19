# Credit Risk Intelligence Agent

A Streamlit-based credit risk intelligence app that generates DuckDB SQL from natural language questions, executes queries on local DuckDB, and uses knowledge chunks for explanation.

## Run locally

1. Install dependencies:
```powershell
python -m pip install -r requirements.txt
```

2. Run the app:
```powershell
streamlit run streamlit_app.py
```

3. Open the browser at `http://localhost:8501`

## Deploy permanently

This project is ready for deployment on Streamlit Community Cloud or any Docker-compatible host.

### Streamlit Community Cloud
1. Push the repo to GitHub.
2. Go to https://streamlit.io/cloud.
3. Connect your GitHub repo.
4. Set the app file to `streamlit_app.py`.
5. Add `GEMINI_API_KEY` as a secret.
6. Deploy and share the public URL.

### Docker deployment
Build the image:
```powershell
docker build -t credit-risk-intelligence-agent .
```

Run the container:
```powershell
docker run -p 8501:8501 --env GEMINI_API_KEY="your_api_key_here" credit-risk-intelligence-agent
```

## Notes
- Keep `GEMINI_API_KEY` private.
- The app uses local DuckDB at `data/duckdb/credit_risk.db` and Chroma embeddings from `vectorstore/chroma_db`.
- If these files are not present, ingest your data first.
