import os
import unittest

# Stable test-only key; production startup must be provisioned independently.
os.environ.setdefault("WORKFLOW_HMAC_KEY", "11" * 32)

