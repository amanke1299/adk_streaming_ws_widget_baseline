# Enhanced Market Data & Widget Agent Documentation

## Overview

The agent has been enhanced to support real-time market data retrieval, intelligent widget generation, and multi-modal interaction (text/audio). The agent intelligently uses Google Search to fetch current market information and generates appropriate visual widgets for displaying data.

## Key Features

### 1. **Google Search Integration**
- Real-time market data fetching
- Current stock prices and quotes
- Market news and financial headlines
- Economic indicators and analysis

**How it works:**
- Agent automatically calls `google_search()` for market-related queries
- Grounds all financial information in current, accurate data
- Examples:
  - "google_search('AAPL stock price')"
  - "google_search('tech stocks news')"
  - "google_search('S&P 500 performance')"

### 2. **Market Data Tools**

#### Market Summary Tool
```python
get_market_summary() → Dict
```
Returns current market indices and data:
- Major indices: S&P 500, NASDAQ, DOW, VIX
- Top gainers and losers
- Market sentiment
- Quick market overview without detailed queries

#### Stock Details Tool
```python
get_stock_details(symbol: str) → Dict
```
Returns detailed stock information for a specific symbol:
- Current price
- Percentage change
- Trading volume
- Market capitalization
- P/E ratio
- Dividend yield
- 52-week high/low

#### Market News Tool
```python
get_market_news() → Dict
```
Returns latest market headlines:
- Financial news from major sources
- Recent earnings reports
- Fed announcements
- Economic data releases
- Market sentiment analysis

### 3. **Intelligent Widget Generation**

The agent automatically generates appropriate widgets based on query content:

#### KPI Cards Widget
**Use cases:** Stock prices, market metrics, key indicators
```json
{
  "widget_type": "kpi_cards",
  "title": "AAPL Stock Performance",
  "kpis": [
    {"label": "Price", "value": "$192.50", "change": "+2.3%"},
    {"label": "Market Cap", "value": "$3.2T", "status": "up"},
    {"label": "P/E Ratio", "value": "28.5", "status": "neutral"}
  ]
}
```

#### Table Widget
**Use cases:** Stock comparisons, side-by-side analysis
```json
{
  "widget_type": "table",
  "title": "AAPL vs MSFT Comparison",
  "columns": ["Metric", "AAPL", "MSFT"],
  "rows": [
    ["Price", "$192.50", "$468.75"],
    ["Change", "+2.3%", "+1.8%"],
    ["P/E Ratio", "28.5", "32.1"]
  ]
}
```

#### Timeseries Chart Widget
**Use cases:** Price trends, historical performance
```json
{
  "widget_type": "timeseries_chart",
  "title": "AAPL Price - Last 3 Months",
  "series": [
    {"date": "2025-01-08", "price": 192.50},
    {"date": "2025-01-07", "price": 188.20},
    ...
  ]
}
```

### 4. **Widget Trigger Keywords**

Widgets are automatically triggered based on user query content:

**KPI Cards Triggers:**
- "price", "stock", "market", "nasdaq", "sp500", "change", "performance", "quote"
- Example: "What's the Apple stock price?" → KPI cards widget

**Table Triggers:**
- "compare", "vs", "versus", "comparison", "rankings", "competitors", "etf"
- Example: "Compare AAPL vs MSFT" → Table widget

**Timeseries Chart Triggers:**
- "trend", "history", "movement", "performance", "gains", "momentum"
- Example: "Show AAPL price trend" → Timeseries chart widget

## Usage Examples

### Example 1: Stock Price Query (TEXT Mode)
```
User: "What's the current price of Apple stock?"

Agent Action:
1. Calls google_search('AAPL stock price')
2. Gets current price: $192.50, +2.3%
3. Routes to KPI cards widget (triggers: "price", "stock")
4. Generates user response + widget payload

User Response: 
"Apple (AAPL) is trading at $192.50, up 2.3% today. The stock has shown 
strong momentum with strong tech sector performance."

Widget Output:
├── Symbol: AAPL
├── Price: $192.50
├── Change: +2.3%
├── Market Cap: $3.2T
└── P/E Ratio: 28.5
```

### Example 2: Stock Comparison (TEXT/AUDIO Mode)
```
User: "Compare Schwab US Dividend ETF and Vanguard High Dividend Yield ETF"

Agent Action:
1. Calls google_search('SCHD vs VYM comparison')
2. Retrieves comparison data
3. Routes to Table widget (triggers: "compare", "vs")
4. Generates response + widget

User Response:
"Both SCHD and VYM are excellent dividend-focused ETFs. SCHD focuses on 
quality dividend growth, while VYM captures broader dividend yields..."

Widget Output:
┌─────────────────┬──────────┬──────────┐
│ Metric          │ SCHD     │ VYM      │
├─────────────────┼──────────┼──────────┤
│ Price           │ $82.45   │ $115.30  │
│ Dividend Yield  │ 3.8%     │ 2.9%     │
│ Expense Ratio   │ 0.06%    │ 0.06%    │
└─────────────────┴──────────┴──────────┘
```

### Example 3: Market News (AUDIO Mode)
```
User: [Audio] "Tell me about today's market news"

Agent Action:
1. Calls get_market_news()
2. Gets latest headlines
3. Generates natural voice response
4. Widget shows news summary

Audio Response:
"Today's market is showing strong performance with the tech sector 
leading gains. The S&P 500 is up 0.45% and NASDAQ up 0.62%. Key news 
includes tech stocks rallying on earnings and the Fed signaling a 
possible rate cut in Q1 2025."

Widget Output:
📰 Market Headlines
├── Tech stocks rally on strong earnings (2h ago)
├── Fed signals rate cut in Q1 2025 (4h ago)
└── Oil prices climb amid tensions (6h ago)
```

### Example 4: Trend Analysis
```
User: "Show me Apple's stock trend over the last 3 months"

Agent Action:
1. Calls google_search('AAPL stock price 3 months trend')
2. Retrieves historical data
3. Routes to Timeseries chart widget (triggers: "trend", "3 months")
4. Generates response + chart

User Response:
"Apple stock has shown an upward trend over the last three months, 
starting from around $188 in October and climbing to $192.50 today, 
reflecting strong tech sector performance and positive investor sentiment."

Widget Output:
[Timeseries Chart showing price movement from $188 → $192.50]
```

## Interaction Flow

```
┌─────────────────────────────────┐
│   User Query (TEXT or AUDIO)    │
└──────────────┬──────────────────┘
               │
               ▼
        ┌──────────────────┐
        │  Agent Processes │
        │  Query Intent    │
        └────────┬─────────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │ Is it a financial query?   │
    │ (stocks, markets, prices)  │
    └────────────┬───────────────┘
                 │
        ┌────────┴────────┐
        │ YES             │ NO
        ▼                 ▼
   ┌─────────┐      ┌──────────┐
   │ Google  │      │ Direct   │
   │ Search  │      │ Answer   │
   └────┬────┘      └────┬─────┘
        │                │
        └────────┬───────┘
                 │
                 ▼
    ┌──────────────────────────┐
    │ Generate Synopsis (3-8   │
    │ bullet points)           │
    └────────────┬─────────────┘
                 │
                 ▼
    ┌──────────────────────────┐
    │ Route to Widget Type     │
    │ (KPI, Table, Chart)      │
    └────────────┬─────────────┘
                 │
        ┌────────┴───────┐
        │ YES (Widget)   │ NO (Markdown)
        ▼                ▼
    ┌────────┐      ┌──────────┐
    │Extract │      │  Return  │
    │Fields  │      │ Markdown │
    │& Build │      │ Response │
    │Widget  │      └──────────┘
    └────┬───┘
         │
         ▼
    ┌──────────────────────────┐
    │ Send to User:            │
    │ - Text/Audio Response    │
    │ - Widget Payload (JSON)  │
    └──────────────────────────┘
```

## Agent Configuration

### Tools Available
1. **google_search** - Real-time web search
2. **market_summary_tool** - Quick market overview
3. **stock_details_tool** - Individual stock information
4. **market_news_tool** - Latest financial headlines
5. **route_widget_tool** - Determines widget type
6. **extract_fields_tool** - Extracts data for widgets
7. **build_widget_tool** - Generates widget JSON

### Model Configuration
- **Model**: Gemini 2.5 Flash with native audio support
- **Audio**: Full duplex streaming (text + audio simultaneous)
- **Response Mode**: Can output text, audio, or both

## Important Rules

### For All Queries
1. ✅ Call `google_search()` for financial/market information
2. ✅ Ground responses in real, current data
3. ✅ Always provide user-facing responses in addition to widgets
4. ✅ Never include raw JSON in user-facing content
5. ✅ Keep widget-building separate from user communication

### For Widget Generation
1. ✅ Use KPI cards for metrics and prices
2. ✅ Use Table widget for comparisons
3. ✅ Use Chart widget for trends
4. ✅ Extract fields from answer text
5. ✅ Build widget after extraction

### For Multi-Modal Interaction
1. ✅ TEXT responses are displayed as-is
2. ✅ AUDIO responses are read aloud naturally
3. ✅ Widgets display on their own
4. ✅ Responses are concise but informative

## Widget Trigger Keywords Reference

### KPI Cards
- kpi, metrics, summary, highlights, price, stock, market, nasdaq, sp500, dow, change, performance, quote

### Table Widget
- compare, comparison, table, list, vs, versus, rankings, competitors, alternatives, etf, mutual fund

### Timeseries Chart
- trend, over time, timeseries, time series, chart, history, historical, performance, movement, gains, decline, momentum

## Testing the Agent

### Test Queries

**Text Queries:**
```
1. "What's the Apple stock price?" 
   → Triggers KPI widget with AAPL data

2. "Compare AAPL vs MSFT"
   → Triggers Table widget with comparison

3. "Show me the S&P 500 trend"
   → Triggers Chart widget with historical data

4. "What's the latest market news?"
   → Displays market headlines

5. "Tell me about tech stocks today"
   → Triggers google_search + appropriate widget
```

**Audio Queries (similar examples spoken):**
```
1. "What's happening in the market?"
2. "Give me Apple's stock information"
3. "Compare Tesla and Nvidia"
4. "Show me dividend ETF options"
```

## Performance Tips

1. **Use Specific Stock Symbols** - Instead of "cheap tech stocks", use "AAPL vs MSFT"
2. **Include Time References** - "3-month trend" vs "long-term performance"
3. **Be Clear on Comparison Type** - "price vs dividend yield vs expense ratio"
4. **Mention Widget Preference** - "show me a chart of..." or "compare in a table..."

## Troubleshooting

### Widget Not Appearing
- Check if answer contains trigger keywords
- Ensure query is financial/market related
- Verify widget_registry.yaml has the widget type

### No Search Results
- Use more specific stock symbols (AAPL not "Apple")
- Include geographic context if needed
- Try searching by company name instead

### Audio Not Working
- Ensure browser has microphone permission
- Check speaker is not muted
- Verify AUDIO modality is selected

## Future Enhancements

1. **Real-Time Data** - Direct API integration with stock data providers
2. **Portfolio Tracking** - Track user's stock portfolio
3. **Alerts** - Set price alerts and notifications
4. **Advanced Charts** - Interactive candlestick charts
5. **Sentiment Analysis** - Market sentiment scoring
6. **Prediction Models** - Price prediction based on historical data
7. **News Sentiment** - NLP-based news sentiment analysis

## API Reference

### google_search(query: str) → str
Performs a web search and returns results.

### get_market_summary() → Dict
Returns current market indices and overview.

### get_stock_details(symbol: str) → Dict
Returns detailed information for a stock symbol.

### get_market_news() → Dict
Returns latest financial headlines and market news.

### route_widget(answer_synopsis: str) → Dict
Routes to appropriate widget type based on answer.

### extract_widget_fields(widget_type: str, text: str) → Dict
Extracts fields from text for widget population.

### build_widget(widget_type: str, fields: Dict) → Dict
Generates final widget JSON with data.
