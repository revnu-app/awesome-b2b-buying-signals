"""Regenerate the directory in README.md from signals.csv using Python 3."""
import csv
import json
from itertools import groupby
from pathlib import Path

root = Path(__file__).resolve().parent
readme = root / "README.md"
marker = "<!-- directory -->"
intro, separator, _ = readme.read_text(encoding="utf-8").partition(marker)
if not separator:
    raise ValueError("README is missing the directory marker")
with (root / "signals.csv").open(encoding="utf-8", newline="") as source:
    rows = list(csv.DictReader(source))
sections = [intro + marker]
seen = set()
for category, group in groupby(rows, key=lambda row: row["Category"]):
    if category in seen:
        raise ValueError(f"Keep all {category} entries together")
    seen.add(category)
    sections.append(f"## {category}")
    for row in group:
        if not all(row.values()) or not row["URL"].startswith("https://"):
            raise ValueError(f"Incomplete entry for {row['Source']}")
        sections.append(
            f"### [{row['Source']}]({row['URL']})\n\n"
            f"{row['Coverage']} · {row['Update pattern']} · Checked {row['Checked']}\n\n"
            f"{row['What to check']}\n\n"
            f"- **Who might care?** {row['Buyer role']}. {row['Example hypothesis']}\n"
            f"- **What could fool you?** {row['False positive']}"
        )
sections.append("## Add a source\n\n[Suggest a public source](CONTRIBUTING.md) with a concrete example and one way to rule it out. For related workflows, see [Awesome AI Growth Agents](https://github.com/revnu-app/awesome-ai-growth-agents).")
readme.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
(root / "docs" / "sources.js").write_text(
    "const sources = " + json.dumps(rows, ensure_ascii=False, indent=2) + ";\n",
    encoding="utf-8",
)
