# Upstream receiver image, pinned: bump together with the custom integration version.
FROM ghcr.io/coreyhayward/ha-blink-live-events:v0.2.0

# The add-on's /data volume is owned by root; run.py prepares it, then drops to the image's user.
USER root
COPY run.py /run.py
ENTRYPOINT ["python", "/run.py"]
