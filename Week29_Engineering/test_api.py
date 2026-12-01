import os

# Test evidence uses a stable, non-production key before Store is constructed.
os.environ.setdefault("WORKFLOW_HMAC_KEY", "11" * 32)
