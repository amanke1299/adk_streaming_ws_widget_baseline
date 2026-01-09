from __future__ import annotations
import logging
from typing import Dict, Any
from .widget_registry import WidgetRegistry

logger = logging.getLogger(__name__)

def route_widget(answer_synopsis: str, *, widget_registry_path: str) -> Dict[str, Any]:
    """Simple rule-based widget router (custom tool).

    Returns:
      {"mode":"WIDGET","widget_type":"kpi_cards","fields":[...]} or {"mode":"MARKDOWN"}
    """
    logger.info(f"Routing widget - synopsis_length: {len(answer_synopsis) if answer_synopsis else 0}")
    reg = WidgetRegistry.from_yaml(widget_registry_path)
    text = (answer_synopsis or "").lower()

    # naive keyword match by configured trigger_keywords
    best = None
    best_score = 0
    for wtype, wd in reg.widgets.items():
        score = 0
        for kw in wd.trigger_keywords:
            if kw.lower() in text:
                score += 1
        if score > best_score:
            best_score = score
            best = wtype
    
    if best and best_score > 0:
        logger.info(f"Widget selected - type: {best}, match_score: {best_score}")
        # fields are advisory; extraction tool will provide actual fields
        return {"mode": "WIDGET", "widget_type": best, "fields": []}
    
    logger.info("No widget match found, using MARKDOWN mode")
    return {"mode": "MARKDOWN"}
