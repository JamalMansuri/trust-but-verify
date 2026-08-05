import os
import sys

# worker.py lives under queue/, which we can't import as a package without
# shadowing the stdlib queue module. Put the directory itself on sys.path
# so tests can just `import worker`.
_QUEUE_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "queue")
sys.path.insert(0, os.path.abspath(_QUEUE_DIR))
