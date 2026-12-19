# Збирати з КОРЕНЯ репозиторію, щоб у контекст потрапила тека data/:
#   docker build -f projects/dash_bread/Dockerfile -t dash-bread .
#   docker run --rm -p 8050:8050 dash-bread
FROM python:3.12-slim

WORKDIR /app
COPY projects/dash_bread/requirements.txt projects/dash_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/dash_bread/requirements.txt

# лише два CSV, які читає застосунок, а не всю теку data/ (у ній є файл на 32 МБ)
COPY data/wfp_food_prices_ukr.csv data/exchange-rates_ukr.csv data/
COPY projects/dash_bread projects/dash_bread

WORKDIR /app/projects/dash_bread
ENV PORT=8050
EXPOSE 8050
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT} --workers 2"]
