# Agent Configuration Reference

## Complete Agent Setup

### Imports
```python
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool, google_search
from ui.widget_router import route_widget
from ui.field_extractor import extract_widget_fields
from ui.widget_builder import build_widget
from agent.ui_state_callbacks import after_tool_callback
```

### Tools Implemented

#### 1. Google Search (Built-in)
```python
from google.adk.tools import google_search

# Automatically available for real-time web searches
# Used for: Stock prices, market news, financial data
```

#### 2. Market Summary Tool
```python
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
        "note": "Use google_search() for real-time stock prices",
    }

market_summary_tool = FunctionTool(get_market_summary)
```

#### 3. Stock Details Tool
```python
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
```

#### 4. Market News Tool
```python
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
        "note": "Use google_search() for latest breaking news",
    }

market_news_tool = FunctionTool(get_market_news)
```

#### 5-7. Widget Tools (Existing, Enhanced)
```python
# Widget routing based on query content
route_widget_tool = FunctionTool(_route_widget_with_registry)

# Field extraction from answer text
extract_fields_tool = FunctionTool(_extract_fields_with_registry)

# Final widget JSON building
build_widget_tool = FunctionTool(_build_widget_with_registry)
```

### Agent Initialization

```python
root_agent = LlmAgent(
    name="root_agent",
    model=os.getenv("ADK_MODEL", "gemini-2.5-flash-native-audio-preview-12-2025"),
    description="Root agent with market data, google search, and UI widget routing (no JSON leaks).",
    instruction=ROOT_INSTRUCTIONS,
    tools=[
        google_search,              # Real-time web search
        market_summary_tool,        # Market overview
        stock_details_tool,         # Stock information
        market_news_tool,           # Financial news
        route_widget_tool,          # Widget selection
        extract_fields_tool,        # Field extraction
        build_widget_tool,          # Widget building
    ],
    after_tool_callback=after_tool_callback,
)
```

## Root Instructions

The agent follows these comprehensive instructions:

### Section A: Information Gathering
- **Rule 1**: For ANY financial/market query → ALWAYS call google_search()
- **Rule 2**: Search for specific data (stock symbols, market news, prices)
- **Rule 3**: Ground responses in real-time data

### Section B: Response Formatting & Widgets
- **Rule 3**: Create answer synopsis (3-8 bullet points)
- **Rule 4**: Route to appropriate widget type:
  - KPI cards → Market/stock data
  - Table → Comparisons
  - Chart → Trends
  - Markdown → General info
- **Rule 5**: If WIDGET mode → Build widget + user response
- **Rule 6**: If MARKDOWN mode → Text response only

### Section C: Widget Use Cases
**KPI Cards**: Stock prices, market indices, company metrics
**Table**: Stock comparisons, company rankings, ETF analysis
**Chart**: Price movements, trends, historical data

### Section D: Important Rules
- Always use google_search() for financial queries
- Never leak JSON to users
- Keep widget JSON separate from user response
- Support both TEXT and AUDIO modalities
- Be concise but informative

## Widget Registry Configuration

### File: ui/widgets.yaml

```yaml
widgets:
  kpi_cards:
    description: "Key metrics and deltas - perfect for stock prices"
    trigger_keywords:
      - kpi, metrics, summary, highlights
      - price, stock, market, nasdaq, sp500, dow
      - change, performance, quote
    template:
      widget_type: "kpi_cards"
      payload:
        title: "{{title}}"
        kpis: "{{kpis}}"

  table:
    description: "Tabular comparison - for comparing stocks, companies"
    trigger_keywords:
      - compare, comparison, table, list
      - vs, versus, rankings, competitors
      - alternatives, etf, mutual fund
    template:
      widget_type: "table"
      payload:
        title: "{{title}}"
        columns: "{{columns}}"
        rows: "{{rows}}"

  timeseries_chart:
    description: "Time series chart - for trends and historical data"
    trigger_keywords:
      - trend, over time, timeseries, time series, chart
      - history, historical, performance
      - movement, gains, decline, momentum
    template:
      widget_type: "timeseries_chart"
      payload:
        title: "{{title}}"
        series: "{{series}}"
```

## Multi-Modal Capability

### TEXT Mode
- Input: User types message in UI
- Processing: Agent processes text query
- Output: Text response + optional widget
- Display: Message history + side panel widgets

### AUDIO Mode
- Input: User speaks to microphone (16kHz PCM)
- Processing: Audio transcribed → agent processes → generates response
- Output: Audio response + optional widget
- Display: Transcript + widgets in side panel + audio playback

## Data Flow Architecture

```
┌─────────────────────────────────────────┐
│           User Interface (Web)          │
│  - TEXT input field                     │
│  - AUDIO microphone input               │
│  - Real-time message display            │
│  - Widget rendering panel               │
└────────────────┬────────────────────────┘
                 │
                 ▼
         ┌───────────────┐
         │  WebSocket    │
         │  Messages     │
         └───────┬───────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │   FastAPI WebSocket        │
    │   Endpoint Handler         │
    └────────────┬───────────────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │   Agent Processing         │
    │   (root_agent)             │
    └────────────┬───────────────┘
                 │
        ┌────────┴──────────┐
        │                   │
        ▼                   ▼
    ┌─────────┐        ┌──────────┐
    │ Google  │        │ Tool     │
    │ Search  │        │ Calls    │
    └────┬────┘        └────┬─────┘
         │                  │
         └────────┬─────────┘
                  │
                  ▼
    ┌──────────────────────────┐
    │ Generate Synopsis +       │
    │ Route Widget Type        │
    └────────────┬─────────────┘
                 │
        ┌────────┴────────┐
        │ WIDGET Mode     │ MARKDOWN Mode
        ▼                 ▼
    ┌────────┐        ┌──────────┐
    │ Build  │        │ Return   │
    │ Widget │        │ Text     │
    └────┬───┘        └────┬─────┘
         │                 │
         └─────────┬───────┘
                   │
                   ▼
    ┌──────────────────────────┐
    │ Send Response + Widget   │
    │ via WebSocket            │
    └────────────┬─────────────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │ UI Receives & Displays     │
    │ - User response            │
    │ - Widget JSON              │
    │ - Audio (if applicable)    │
    └────────────────────────────┘
```

## Integration Points

### With UI (WebSocket)
- Sends: `{type: "llm_chunk_text/audio", delta: "...", turn_id: "..."}`
- Sends: `{type: "ui_widget", payload: {...}, turn_id: "..."}`
- Receives: `{mime_type: "text/plain", data: "..."}`
- Receives: `{mime_type: "audio/pcm", data: "base64..."}`

### With Backend (FastAPI)
- Receives websocket connections from UI
- Routes to agent via ADK Runner
- Manages sessions and state
- Sends agent outputs back to UI

### With ADK Framework
- Uses LlmAgent for orchestration
- Uses FunctionTool for tool wrapping
- Uses after_tool_callback for state management
- Uses google_search from built-in tools

## Error Handling

### Agent-Level
- Gracefully handles tool failures
- Falls back to text response if widget fails
- Logs errors for debugging

### Tool-Level
- google_search: Returns search results or empty
- market_*_tool: Return demo data if unavailable
- Widget tools: Return null if extraction fails

### WebSocket-Level
- Connection errors → automatic reconnect (3s retry)
- Message parsing errors → error response
- Timeout errors → timeout message

## Performance Optimization

### Caching
- Widget definitions cached from YAML
- Tool results can be cached

### Async Processing
- All operations async (FastAPI + ADK)
- Parallel tool execution where possible
- Non-blocking WebSocket communication

### Data Compression
- Audio: Base64 encoded PCM (33% overhead)
- Text: JSON strings (minimal overhead)
- Widget: Optimized JSON structure

## Configuration Variables

### Environment
```bash
ADK_MODEL=gemini-2.5-flash-native-audio-preview-12-2025
WIDGET_REGISTRY_PATH=ui/widgets.yaml
```

### Runtime
```python
WIDGET_REGISTRY_PATH = str(Path(__file__).resolve().parents[1] / "ui" / "widgets.yaml")
APP_NAME = "adk-streaming-ws-widget"
```

### Model
```python
model="gemini-2.5-flash-native-audio-preview-12-2025"
streaming_mode=StreamingMode.BIDI
response_modalities=["AUDIO"] or ["TEXT"]
output_audio_transcription=True (for AUDIO mode)
```

## Security Considerations

- ✅ No API keys exposed in code
- ✅ User queries processed securely
- ✅ Session IDs unique per connection
- ✅ Audio permissions required from user
- ✅ HTTPS recommended for production
- ✅ Session data isolated per user

## Testing & Validation

### Unit Tests
- Test market_summary_tool() returns correct structure
- Test stock_details_tool(symbol) with various symbols
- Test market_news_tool() returns headlines
- Test widget routing logic

### Integration Tests
- Test agent with market queries
- Test widget generation pipeline
- Test WebSocket communication
- Test TEXT and AUDIO modes

### Manual Testing
- See SAMPLE_TEST_QUERIES.md for 50+ test cases
- Test each widget type (KPI, Table, Chart)
- Test both modalities (TEXT, AUDIO)
- Test error cases

## Monitoring & Debugging

### Logs to Check
- Agent tool calls (which tools executed)
- Search results (google_search output)
- Widget routing decisions
- Field extraction results
- WebSocket messages

### Debug Mode
```python
# Enable verbose logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Browser Console (F12)
- WebSocket messages
- UI rendering issues
- Audio stream errors
- Widget JSON structure
