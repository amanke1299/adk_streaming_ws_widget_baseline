# Market Agent - Developer Quick Reference

## Quick Start

### 1. Running the Agent
```bash
cd adk_streaming_ws_widget_baseline
uvicorn app.main:app --port 8090
```

Then open browser to `http://localhost:8090`

### 2. Test Market Queries

**Via Text UI:**
- "What's the current Apple stock price?"
- "Compare AAPL vs MSFT stocks"
- "Show me market news today"
- "What's the S&P 500 performance?"

**Via Audio UI:**
- Click "🎤 Audio" button
- Click "🎤 Start Audio"
- Say any of the above queries

### 3. Expected Behavior

Query Type → Widget Type → Example Output
```
"Stock price" → KPI cards → Price, Change %, Market Cap
"Compare X vs Y" → Table → Side-by-side comparison
"Show trend" → Chart → Time-series visualization
"General info" → Markdown → Text response only
```

## Architecture Overview

```
User Query (Text/Audio)
    ↓
Agent Routes:
├─ Is it financial? → Yes → google_search()
└─ Is it general? → Yes → Direct answer

After Search/Analysis:
    ↓
Extract Answer Synopsis
    ↓
Route to Widget (KPI/Table/Chart)
    ↓
Generate Widget + User Response
    ↓
Send to UI (WebSocket)
```

## Key Files

| File | Purpose |
|------|---------|
| `google_search_agent/agent.py` | Agent configuration, tools, instructions |
| `ui/widgets.yaml` | Widget definitions and trigger keywords |
| `static/index.html` | Multi-modal UI (text + audio) |
| `static/js/app.js` | WebSocket communication |
| `app/main.py` | FastAPI backend, WebSocket handler |

## Tools Available

```python
# Google Search (real-time web data)
google_search(query: str) → str

# Market Data (demo data, no API)
get_market_summary() → Dict      # Major indices
get_stock_details(symbol) → Dict # Stock info
get_market_news() → Dict         # Headlines

# Widget Tools
route_widget(synopsis) → Dict         # Decides widget type
extract_widget_fields(...) → Dict     # Extracts fields
build_widget(...) → Dict              # Builds widget JSON
```

## Widget Types & Triggers

```yaml
KPI Cards:
  - Triggers: price, stock, market, nasdaq, quote, change
  - Best for: Single metrics, key indicators
  - Example: Stock prices, indices

Table:
  - Triggers: compare, vs, comparison, table, competitors
  - Best for: Side-by-side data
  - Example: AAPL vs MSFT

Chart:
  - Triggers: trend, history, movement, performance, gains
  - Best for: Time-series data
  - Example: Price over 3 months
```

## Example Usage

### Stock Price Query
```
Input: "AAPL stock price?"
↓
Agent:
  1. Calls google_search('AAPL stock price')
  2. Gets data: $192.50, +2.3%
  3. Routes to KPI widget (trigger: "price", "stock")
  4. Extracts fields: symbol, price, change
  5. Builds widget JSON
↓
Output:
  - User Response: "Apple is trading at $192.50, up 2.3%..."
  - Widget: KPI card showing price, change, market cap
```

### Comparison Query
```
Input: "Compare AAPL and MSFT"
↓
Agent:
  1. Calls google_search for both stocks
  2. Routes to Table widget (trigger: "compare")
  3. Extracts fields: symbol, price, change, pe_ratio
  4. Builds table JSON
↓
Output:
  - User Response: "Both are tech leaders. AAPL... MSFT..."
  - Widget: Table with side-by-side comparison
```

## Modality Support

### Text Mode
- Input: Type in text field
- Output: Text response + optional widget
- Display: Messages, transcript, widgets in side panel

### Audio Mode
- Input: Microphone (16kHz PCM)
- Output: Audio response + optional widget
- Display: Transcript + widgets appear alongside audio

## Agent Instructions Summary

The agent follows these key rules:

1. **Always search for financial queries**
   ```python
   if "stock" or "market" or "price" or "news":
       google_search(query)
   ```

2. **Generate appropriate widgets**
   ```python
   Synopsis → route_widget() → widget_type (KPI/Table/Chart)
   ```

3. **Keep responses clean**
   - User gets readable text/audio
   - No JSON in user-facing response
   - Widget JSON sent separately

4. **Support both modalities**
   - TEXT: Plain text response
   - AUDIO: Natural speech

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Widget not showing | Check trigger keywords in widgets.yaml |
| No search results | Use specific symbols (AAPL not Apple) |
| Audio not working | Check microphone permission, switch modality |
| Agent not responding | Check backend server is running |
| JSON appearing in response | Agent needs updated instructions |

## Customization

### Add New Tool
```python
def my_tool(param: str) -> Dict:
    """Description of what tool does."""
    return {"result": "data"}

my_tool_wrapped = FunctionTool(my_tool)

# Add to tools list in LlmAgent
tools=[
    google_search,
    my_tool_wrapped,  # Add here
    ...
]
```

### Add New Widget Type
1. Edit `ui/widgets.yaml`:
   ```yaml
   my_widget:
     description: "My custom widget"
     trigger_keywords: ["keyword1", "keyword2"]
     template:
       widget_type: "my_widget"
       payload:
         field1: "{{field1}}"
   ```

2. Update trigger detection in agent instructions

3. Implement widget rendering in UI (static/js/app.js)

### Update Agent Instructions
Edit `ROOT_INSTRUCTIONS` in `agent.py`:
```python
ROOT_INSTRUCTIONS = """
New instructions here...
"""
```

## Testing Commands

### Test in Terminal
```bash
# Test google_search
python3 -c "
from google.adk.tools import google_search
result = google_search('AAPL stock price')
print(result)
"

# Test agent
python3 -c "
from google_search_agent.agent import root_agent
print(root_agent.name)
print(root_agent.tools)
"
```

### Test via Web UI
1. Open http://localhost:8090
2. Select TEXT or AUDIO modality
3. Type or speak query:
   - "What's Apple's price?"
   - "Compare tech stocks"
   - "Show market news"

## Performance Metrics

| Metric | Value |
|--------|-------|
| Search latency | 500-2000ms |
| Agent response | 1-5s |
| Widget rendering | <100ms |
| Total E2E | 2-7s typical |

## References

- [ADK Documentation](https://github.com/google/adk-docs)
- [Google Search API](https://developers.google.com/custom-search)
- [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- [FastAPI](https://fastapi.tiangolo.com/)

## Support

For issues:
1. Check browser console (F12) for errors
2. Review backend logs
3. Enable debug mode
4. Check widgets.yaml syntax
5. Verify all tools are registered

## Next Steps

1. ✅ Test with sample queries
2. ✅ Switch between TEXT and AUDIO modes
3. ✅ Try different widget types
4. ✅ Customize agent instructions
5. ✅ Add custom tools/widgets as needed
