FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STUDENT_RAG_HOME=/app/.runtime
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 student \
    && mkdir -p /app/.runtime /app/docs && chown student:student /app/.runtime /app/docs
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=student:student src/ src/
COPY --chown=student:student scripts/ scripts/
COPY --chown=student:student data/ data/
COPY --chown=student:student .streamlit/ .streamlit/
COPY --chown=student:student app.py ./
USER student
EXPOSE 8501
HEALTHCHECK --interval=15s --timeout=4s --start-period=25s \
    CMD python -c "from urllib.request import urlopen; assert urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3).read().strip() == b'ok'"
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
