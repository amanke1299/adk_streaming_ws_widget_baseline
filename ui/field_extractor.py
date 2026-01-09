from __future__ import annotations
import logging
from typing import Any, Dict, List
import re
from .widget_registry import WidgetRegistry

logger = logging.getLogger(__name__)

def _extract_kpis(text: str) -> List[Dict[str, str]]:
    logger.info(f"Extracting KPIs - text_length: {len(text)}")
    kpis: List[Dict[str, str]] = []
    for line in text.splitlines():
        line = line.strip("-* 	")
        m = re.match(r"^([A-Za-z][A-Za-z0-9 /_-]{1,40})\s*[:=-]\s*(.+)$", line)
        if not m:
            continue
        label = m.group(1).strip()
        rest = m.group(2).strip()
        delta = ""
        dm = re.search(r"\(([^)]+)\)", rest)
        if dm:
            delta = dm.group(1).strip()
            rest = re.sub(r"\([^)]+\)", "", rest).strip()
        kpis.append({"label": label, "value": rest, "delta": delta})
    logger.info(f"KPIs extracted - count: {len(kpis)}")
    return kpis[:8]

def _extract_table(text: str) -> Dict[str, Any]:
    logger.info(f"Extracting table - text_length: {len(text)}")
    lines = [l.rstrip() for l in text.splitlines() if l.strip()]
    for i in range(len(lines) - 2):
        if "|" in lines[i] and "|" in lines[i+1] and re.search(r"\|\s*-", lines[i+1]):
            header = [c.strip() for c in lines[i].strip("|").split("|")]
            rows = []
            j = i + 2
            while j < len(lines) and "|" in lines[j]:
                rows.append([c.strip() for c in lines[j].strip("|").split("|")])
                j += 1
            logger.info(f"Markdown table extracted - columns: {len(header)}, rows: {len(rows)}")
            return {"columns": header, "rows": rows}
    rows = []
    for line in lines:
        line2 = line.strip("-* 	")
        m = re.match(r"^(.+?)\s*[:=-]\s*(.+)$", line2)
        if m:
            rows.append([m.group(1).strip(), m.group(2).strip()])
    logger.info(f"Key-value table extracted - rows: {len(rows)}")
    return {"columns": ["Item", "Value"], "rows": rows[:15]}

def _extract_timeseries(text: str) -> List[Dict[str, Any]]:
    logger.info(f"Extracting timeseries - text_length: {len(text)}")
    pts = []
    for line in text.splitlines():
        line2 = line.strip("-* 	")
        m = re.match(r"^(\d{4}(?:-\d{2})?)\s*[:=-]\s*([-+]?\d+(?:\.\d+)?)", line2)
        if m:
            pts.append({"t": m.group(1), "v": float(m.group(2))})
    logger.info(f"Timeseries points extracted - count: {len(pts)}")
    return pts[:200]

def extract_widget_fields(widget_type: str, answer_text_for_extraction: str, *, widget_registry_path: str, default_title: str="Result") -> Dict[str, Any]:
    logger.info(f"Extracting widget fields - widget_type: {widget_type}, text_length: {len(answer_text_for_extraction) if answer_text_for_extraction else 0}")
    reg = WidgetRegistry.from_yaml(widget_registry_path)
    if not reg.get(widget_type):
        logger.error(f"Unknown widget_type: {widget_type}")
        raise ValueError(f"Unknown widget_type: {widget_type}")
    text = answer_text_for_extraction or ""
    out: Dict[str, Any] = {"title": default_title}

    if widget_type == "kpi_cards":
        out["kpis"] = _extract_kpis(text) or [{"label":"Summary","value":text.strip()[:180],"delta":""}]
        logger.info(f"KPI card fields extracted - kpi_count: {len(out['kpis'])}")
        return out
    if widget_type == "table":
        out.update(_extract_table(text))
        return out
    if widget_type == "timeseries_chart":
        out["series"] = _extract_timeseries(text) or [{"t":"sample","v":0}]
        return out
    return out
