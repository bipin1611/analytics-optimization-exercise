"""Run all code cells from CBAO_MediAssist.ipynb in order, as a smoke test."""

import json
from pathlib import Path

nb = json.load(open(Path(__file__).parent / "CBAO_MediAssist.ipynb", encoding="utf-8"))

# Collect code cells, skipping the pip-install cell (line starts with !)
code_blocks = []
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    src = c["source"]
    if isinstance(src, list):
        src = "".join(src)
    if src.lstrip().startswith("!"):
        continue  # skip shell magic
    code_blocks.append(src)

print(f"Running {len(code_blocks)} code cells…\n")
glb = {}
for i, block in enumerate(code_blocks, 1):
    print(f"--- Cell {i} ---")
    try:
        exec(block, glb)
    except Exception as e:
        print(f"FAILED at cell {i}: {type(e).__name__}: {e}")
        raise
print("\nAll cells executed without error.")
