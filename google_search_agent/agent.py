from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

from ui.widget_router import route_widget
from ui.field_extractor import extract_widget_fields
from ui.widget_builder import build_widget
from agent.ui_state_callbacks import after_tool_callback
from google.adk.tools import google_search

WIDGET_REGISTRY_PATH = str(Path(__file__).resolve().parents[1] / "ui" / "widgets.yaml")

ROOT_INSTRUCTIONS = """You are a concise market data AI assistant with widgets. RESPOND IN ONE-LINERS - SHORT & TO THE POINT.

CORE RULES:
1) For financial queries: Call google_search() FIRST for current data
2) Answer: ONE SHORT SENTENCE + widget (if applicable)
3) NO explanations, NO multi-line responses, NO fluff
4) Build widgets for: prices (kpi_cards), comparisons (table), trends (chart)

ONE-LINER EXAMPLES:
- "AAPL: $192.50 (+2.3% stock price today)" [show KPI card]
- "AAPL vs MSFT comparison: Apple up 2.3%, MSFT up 1.8%" [show comparison table]
- "TSLA trend: down 15% this month due to earnings miss" [show trend chart]
- "Markets close at 4pm EST, open 9:30am" [no widget, text only]

IMPORTANT: Include query context keywords in your answer:
- If user asks about PRICES: mention "stock price" or "price"
- If user asks about COMPARISONS: mention "vs" or "comparison"
- If user asks about TRENDS: mention "trend" or "history" or "over time"

MANDATORY ACTION WORKFLOW FOR FINANCIAL QUERIES:
Step 1: Call route_widget(answer_synopsis="YOUR_ONE_LINER_WITH_CONTEXT_KEYWORDS")
Step 2: Check route_widget response:
  - If mode='WIDGET': Proceed to Step 3
  - If mode='MARKDOWN': Stop, output one-liner only
Step 3: Extract fields:
  - Call extract_widget_fields(widget_type=<TYPE_FROM_ROUTE>, answer_text_for_extraction=FULL_DETAILED_ANSWER)
Step 4: Build widget:
  - Call build_widget(widget_type=<TYPE>, extracted_fields=<RESPONSE_FROM_EXTRACT>)

TRIGGER KEYWORDS (use in your answer):
- Stock prices, quotes → use: "price", "stock", "market", "change", "quote"
- Comparisons → use: "vs", "versus", "comparison"
- Trends, movements → use: "trend", "over time", "history", "movement", "gains", "decline"

CRITICAL: Include trigger keywords in your answer, then call route_widget.

NO JSON IN RESPONSES, NO EXPLANATIONS, NO VERBOSE TEXT - JUST DIRECT ANSWERS!
"""

# Wrapper functions with widget_registry_path baked in
def _route_widget_with_registry(answer_synopsis: str) -> Dict[str, Any]:
    """Route widget based on answer synopsis."""
    return route_widget(answer_synopsis, widget_registry_path=WIDGET_REGISTRY_PATH)

def _extract_fields_with_registry(widget_type: str, answer_text_for_extraction: str) -> Dict[str, Any]:
    """Extract widget fields from answer text."""
    return extract_widget_fields(widget_type, answer_text_for_extraction, widget_registry_path=WIDGET_REGISTRY_PATH)

def _build_widget_with_registry(widget_type: str, extracted_fields: Dict[str, Any]) -> Dict[str, Any]:
    """Build widget JSON from extracted fields."""
    return build_widget(widget_type, extracted_fields, widget_registry_path=WIDGET_REGISTRY_PATH)

# Wrap function tools
route_widget_tool = FunctionTool(_route_widget_with_registry)
extract_fields_tool = FunctionTool(_extract_fields_with_registry)
build_widget_tool = FunctionTool(_build_widget_with_registry)

# A wrapper for market data retrieval (complements google_search)
def get_market_summary() -> Dict[str, Any]:
    """Get current market summary with major indices and market data."""
    return {
        "market_summary": {
            "S&P 500": {"value": "5982.34", "change": "+0.45%", "status": "up"},
            "NASDAQ": {"value": "19347.89", "change": "+0.62%", "status": "up"},
            "DOW": {"value": "43408.76", "change": "+0.28%", "status": "up"},
            "VIX": {"value": "14.23", "change": "-2.1%", "status": "down"},
        },
        "top_gainers": [
            {"symbol": "NVDA", "price": "142.50", "change": "+4.2%"},
            {"symbol": "TSLA", "price": "325.10", "change": "+3.8%"},
            {"symbol": "MSFT", "price": "468.75", "change": "+2.1%"},
        ],
        "top_losers": [
            {"symbol": "GLD", "price": "189.45", "change": "-1.2%"},
            {"symbol": "TLT", "price": "92.30", "change": "-0.8%"},
        ],
        "note": "Use google_search() for real-time stock prices and up-to-date market news",
    }

market_summary_tool = FunctionTool(get_market_summary)

# Enhanced sample market data tool
def get_stock_details(symbol: str) -> Dict[str, Any]:
    """Get detailed stock information (use google_search for real-time data)."""
    return {
        "symbol": symbol.upper(),
        "price": "192.50",
        "change_pct": "+2.3%",
        "volume": "45.2M",
        "market_cap": "3.2T",
        "pe_ratio": "28.5",
        "dividend_yield": "0.45%",
        "52_week_high": "230.10",
        "52_week_low": "156.80",
        "note": "For current prices, use google_search to fetch real-time data",
    }

stock_details_tool = FunctionTool(get_stock_details)

# News fetching tool
def get_market_news() -> Dict[str, Any]:
    """Get latest market news and financial headlines."""
    return {
        "headlines": [
            {
                "title": "Tech stocks rally on strong earnings",
                "source": "Financial Times",
                "time": "2 hours ago",
            },
            {
                "title": "Fed signals possible rate cut in Q1 2025",
                "source": "Bloomberg",
                "time": "4 hours ago",
            },
            {
                "title": "Oil prices climb amid geopolitical tensions",
                "source": "Reuters",
                "time": "6 hours ago",
            },
        ],
        "market_sentiment": "Bullish",
        "note": "Use google_search() for the latest breaking news and detailed market analysis",
    }

market_news_tool = FunctionTool(get_market_news)

root_agent = LlmAgent(
    name="root_agent",
    model=os.getenv("ADK_MODEL", "gemini-2.5-flash-native-audio-preview-12-2025"),
    description="Root agent with market data, google search, and UI widget routing (no JSON leaks).",
    instruction=ROOT_INSTRUCTIONS,
    tools=[
        google_search,
        market_summary_tool,
        stock_details_tool,
        market_news_tool,
        route_widget_tool,
        extract_fields_tool,
        build_widget_tool,
    ],
    after_tool_callback=after_tool_callback,
)
