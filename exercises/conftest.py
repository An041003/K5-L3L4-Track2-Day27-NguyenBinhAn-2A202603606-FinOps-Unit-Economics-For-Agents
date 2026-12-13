import sys
from pathlib import Path

# Cho phép test import _loader và common/ từ thư mục exercises/.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
