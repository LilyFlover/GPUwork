"""Read one completed B report without altering the layout or report."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

report, top, route_log = sys.argv[1:]
root = ElementTree.parse(report).getroot()
items = root.find("items")
if (root.tag != "report-database" or items is None or
        root.findtext("top-cell") != top or root.find("categories") is None):
    raise SystemExit("Unexpected KLayout report structure or top cell")

counts = Counter()
for item in items:
    category = item.findtext("category")
    if item.tag != "item" or not category:
        raise SystemExit("Malformed KLayout report item")
    counts[category] += 1

log = Path(route_log).read_text(encoding="utf-8", errors="replace")
# Require the router's explicit summary, never infer zero from an absent report.
route_counts = re.findall(r"(?m)^\[INFO DRT-0199\]\s+Number of violations\s*=\s*(\d+)\.?[ \t]*$", log)
last_count = int(route_counts[-1]) if route_counts else None
print(json.dumps({
    "klayout_items": sum(counts.values()),
    "klayout_categories": dict(sorted(counts.items())),
    "last_drt_0199_violations": last_count,
    "status": ("violations_present" if counts or (last_count is not None and last_count > 0)
               else "pending_route_evidence_review"),
}, indent=2))
