from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, Optional
import yaml

@dataclass
class WidgetDef:
    widget_type: str
    description: str
    trigger_keywords: list[str]
    template: Dict[str, Any]

class WidgetRegistry:
    def __init__(self, widgets: Dict[str, WidgetDef]):
        self.widgets = widgets

    @staticmethod
    def from_yaml(path: str) -> "WidgetRegistry":
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        widgets = {}
        for k, v in (data.get("widgets") or {}).items():
            widgets[k] = WidgetDef(
                widget_type=k,
                description=v.get("description",""),
                trigger_keywords=v.get("trigger_keywords") or [],
                template=v.get("template") or {},
            )
        return WidgetRegistry(widgets)

    def get(self, widget_type: str) -> Optional[WidgetDef]:
        return self.widgets.get(widget_type)
