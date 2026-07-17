from __future__ import annotations

import sys
from pathlib import Path

package_dir = Path(__file__).resolve().parent
project_root = package_dir.parent

if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

__path__ = [str(package_dir), str(project_root)]

