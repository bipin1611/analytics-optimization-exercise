"""Capture exact stats from the notebook for the report."""

import json
from pathlib import Path

nb = json.load(open(Path(__file__).parent / "CBAO_MediAssist.ipynb", encoding="utf-8"))
code_blocks = []
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    src = c["source"]
    if isinstance(src, list):
        src = "".join(src)
    if src.lstrip().startswith("!"):
        continue
    code_blocks.append(src)

glb = {}
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    for block in code_blocks:
        exec(block, glb)

# Now print the exact numbers we need
print("=" * 60)
print("EXACT STATS FOR REPORT")
print("=" * 60)
print(f"Training corpus size  : {len(glb['corpus_df'])}")
print(f"Log sessions          : {glb['logs']['session_id'].nunique()}")
print(f"Log turns             : {len(glb['logs'])}")
print(f"Mean utterance length : {glb['corpus_df']['n_tokens'].mean():.2f} (sigma={glb['corpus_df']['n_tokens'].std():.2f})")
print(f"Total tokens          : {len(glb['tokens'])}")
print(f"Unique tokens         : {len(set(glb['tokens']))}")
print()
print("Intent distribution in log (%):")
print(glb['logs']['true_intent'].value_counts(normalize=True).mul(100).round(1))
print()
print(f"Macro-F1              : {glb['macro_f1']:.3f}")
print(f"Weighted-F1           : {glb['weighted_f1']:.3f}")
print(f"Overall fallback rate : {glb['overall_fb']:.1f}%")
print(f"Emergency miss rate   : {glb['emerg_miss_rate']:.1f}%")
print(f"Completion rate       : {glb['completion_rate']:.1f}%")
print(f"TTFR                  : {glb['ttfr_ms']:.0f} ms")
print(f"Median session length : {glb['median_len']:.0f} turns")
print(f"Mean sentiment        : {glb['mean_sentiment']:.3f}")
print(f"Bottom-10% sentiment  : {glb['bottom10_threshold']:.3f}")
print()
print("Per-intent fallback rate (top 5):")
print(glb['per_intent_fb'].head(5).to_string())
print()
print("Emergency miss details:")
emerg = glb['logs'][glb['logs']['true_intent'] == 'emergency_redirect']
print(f"  Total emergency turns: {len(emerg)}")
print(f"  Misclassified       : {(emerg['predicted_intent'] != 'emergency_redirect').sum()}")
print(f"  Mostly classified as: {emerg.loc[emerg['predicted_intent'] != 'emergency_redirect', 'predicted_intent'].mode().tolist()}")
print()
print("Cluster sizes (%):")
import pandas as pd
print(pd.Series(glb['clusters']).value_counts(normalize=True).mul(100).round(1).sort_index().to_string())
