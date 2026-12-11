# Logethos status

Public status page for Logethos services, checked every 10 minutes by GitHub Actions
(`.github/workflows/check.yml`, `scripts/check.py`). When a service stops answering, an issue
labelled `incident` is opened (watchers get an email); it closes itself on recovery.

Page: https://logethos.github.io/status/ (custom domain `status.logethos.com` once its DNS
CNAME points at `logethos.github.io`).
