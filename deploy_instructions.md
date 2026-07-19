# Deployment Instructions

## Local Streamlit deployment

1. Install dependencies:
```powershell
python -m pip install -r requirements.txt
```

2. Run the app:
```powershell
streamlit run streamlit_app.py
```

3. Open the app in your browser:
- http://localhost:8501

## Docker deployment

1. Build the image:
```powershell
docker build -t credit-risk-intelligence-agent .
```

2. Run the container:
```powershell
docker run -p 8501:8501 --env GEMINI_API_KEY="your_api_key_here" credit-risk-intelligence-agent
```

3. Open the app in your browser:
- http://localhost:8501

## Recommended production deployment

- Use a managed container service such as Cloud Run, Render, or Azure App Service.
- Store `GEMINI_API_KEY` as a secret/env var in the service.
- Use only read-only volumes for the DuckDB and Chroma files if you want persistence.
- For a real production deployment, consider using an API backend instead of Streamlit.
