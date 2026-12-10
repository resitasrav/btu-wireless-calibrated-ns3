#!/usr/bin/env python3
"""P09 frekans bazli Friis referans kaybi testleri."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from estimate_calibration import friis_reference_loss_db


def test_friis_reference_loss():
    loss_24 = friis_reference_loss_db(2.4)
    loss_5 = friis_reference_loss_db(5.0)

    assert abs(loss_24 - 40.0520) < 0.001
    assert abs(loss_5 - 46.4272) < 0.001
    assert abs((loss_5 - loss_24) - 6.3752) < 0.001


if __name__ == "__main__":
    test_friis_reference_loss()
    print("P09 Friis reference loss: PASS")
