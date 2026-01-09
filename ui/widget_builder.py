from __future__ import annotations
import logging
from typing import Any, Dict
from .widget_registry import WidgetRegistry

logger = logging.getLogger(__name__)

def _render_template(obj: Any, fields: Dict[str, Any]) -> Any:
    if isinstance(obj, str):
        # very small templating: "{{key}}"
        out = obj
        for k, v in fields.items():
            out = out.replace("{{"+k+"}}", str(v))
        return out
    if isinstance(obj, dict):
        return {k: _render_template(v, fields) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_render_template(v, fields) for v in obj]
    return obj

def build_widget(widget_type: str, extracted_fields: Dict[str, Any], *, widget_registry_path: str) -> Dict[str, Any]:
    logger.info(f"Building widget - widget_type: {widget_type}, fields_count: {len(extracted_fields)}")
    reg = WidgetRegistry.from_yaml(widget_registry_path)
    wd = reg.get(widget_type)
    if not wd:
        logger.error(f"Unknown widget_type: {widget_type}")
        raise ValueError(f"Unknown widget_type: {widget_type}")
    # template has widget_type + payload
    templ = wd.template
    rendered = _render_template(templ, extracted_fields)
    logger.info(f"Widget rendered successfully - size: {str(len(str(rendered)))} bytes")
    return rendered
