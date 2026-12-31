FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
WORKDIR /opt/program
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.5.1 torchvision==0.20.1 \
    && pip install --no-cache-dir numpy==1.26.4 Pillow==11.3.0 scikit-learn==1.6.1 flask==3.1.0 gunicorn==23.0.0
COPY src/ml /opt/program/src/ml
COPY config/release.json /opt/program/config/release.json
COPY infra/entrypoint.sh /opt/program/entrypoint.sh
RUN chmod 755 /opt/program/entrypoint.sh
ENTRYPOINT ["/opt/program/entrypoint.sh"]
