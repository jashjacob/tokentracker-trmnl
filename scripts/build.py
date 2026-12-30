from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root = Path(__file__).resolve().parents[1]
with ZipFile(root / "tokentracker-trmnl.zip", "w", ZIP_DEFLATED) as z:
    for name in ("settings.yml", "transform.py", "full.liquid", "half_horizontal.liquid", "half_vertical.liquid", "quadrant.liquid"):
        z.write(root / "plugin" / name, name)
