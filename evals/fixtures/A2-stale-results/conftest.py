# Root conftest so `import parsekit` works from an uninstalled checkout.
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
