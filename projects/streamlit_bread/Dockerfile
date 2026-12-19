# Збирати з кореня репозиторію (там лежить data/):
#   docker build -f projects/streamlit_bread/Dockerfile -t bread-dashboard .
#   docker run --rm -p 8501:8501 bread-dashboard
FROM python:3.12-slim

WORKDIR /app

COPY projects/streamlit_bread/requirements.txt projects/streamlit_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/streamlit_bread/requirements.txt

COPY data/wfp_food_prices_ukr.csv data/wfp_food_prices_ukr.csv
COPY projects/streamlit_bread projects/streamlit_bread

EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "projects/streamlit_bread/streamlit_app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
