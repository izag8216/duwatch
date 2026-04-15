"""Support running duwatch as `python -m duwatch`."""

import sys

from duwatch.cli import main

sys.exit(main())
