from __future__ import annotations
import logging
from google.adk.tools.tool_context import ToolContext

logger = logging.getLogger(__name__)

def after_tool_callback(tool, args, tool_context: ToolContext, tool_response):
    """Called after each tool execution to capture UI state."""
    ui = tool_context.state.get("ui") or {}
    tool_context.state["ui"] = ui

    tool_name = getattr(tool, "name", None) or getattr(tool, "__name__", "")
    logger.info(f"Tool executed - name: {tool_name}, args: {args}")

    if tool_name == "route_widget":
        mode = (tool_response or {}).get("mode", "MARKDOWN")
        widget_type = (tool_response or {}).get("widget_type")
        logger.info(f"Widget routing - mode: {mode}, widget_type: {widget_type}")
        ui["mode"] = mode
        if mode == "WIDGET":
            ui["widget_type"] = widget_type
        else:
            ui.pop("widget_type", None)
            ui.pop("widget_payload", None)

    if tool_name == "extract_widget_fields":
        logger.info(f"Fields extracted - count: {len(tool_response) if isinstance(tool_response, dict) else 'N/A'}")
        ui["extracted_fields"] = tool_response

    if tool_name == "build_widget":
        logger.info(f"Widget built - type: {tool_response.get('widget_type') if isinstance(tool_response, dict) else 'N/A'}")
        ui["widget_payload"] = tool_response

    return None
