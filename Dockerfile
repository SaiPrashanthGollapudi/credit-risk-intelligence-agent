FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./
COPY streamlit_app.py ./
COPY pyproject.toml README.md ./
COPY agent ./agent
COPY llm ./llm
COPY tools ./tools
COPY vectorstore ./vectorstore

RUN python -m pip install --upgrade pip
RUN python -m pip install --no-cache-dir -r requirements.txt

EXPOSE 8501

ENTRYPOINT ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
