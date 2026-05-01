FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY github-plugin-github-openai-curated-complete/repo/pyproject.toml github-plugin-github-openai-curated-complete/repo/README.md ./
COPY github-plugin-github-openai-curated-complete/repo/src ./src

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir .

CMD ["python", "-m", "api_data_pipeline"]
