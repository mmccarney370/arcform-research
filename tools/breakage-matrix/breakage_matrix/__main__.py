# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""Allow `python -m breakage_matrix`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
