FROM python:3.12-slim

WORKDIR /workspace

RUN pip install --no-cache-dir pytest==8.3.5

CMD ["pytest", "-q", "--tb=short", "-p", "no:cacheprovider"]