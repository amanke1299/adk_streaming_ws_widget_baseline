# Sample Test Queries for Market Agent

This file contains example queries to test the enhanced market agent with Google Search integration and widget generation.

## Stock Price Queries

### Basic Stock Price
- **Query**: "What is the current price of Apple stock?"
- **Expected**: KPI cards widget showing AAPL price, change %, market cap
- **Widget Type**: KPI Cards
- **Tools Used**: google_search

- **Query**: "TSLA stock price"
- **Expected**: Tesla stock information in KPI cards
- **Widget Type**: KPI Cards
- **Tools Used**: google_search

- **Query**: "Give me the Microsoft stock quote"
- **Expected**: MSFT data with key metrics
- **Widget Type**: KPI Cards
- **Tools Used**: google_search

### Market Index Queries
- **Query**: "What's the S&P 500 today?"
- **Expected**: KPI cards with S&P 500 value, change, status
- **Widget Type**: KPI Cards
- **Tools Used**: google_search, market_summary_tool

- **Query**: "How is NASDAQ performing?"
- **Expected**: NASDAQ index value and change
- **Widget Type**: KPI Cards
- **Tools Used**: google_search, market_summary_tool

- **Query**: "Check the Dow Jones"
- **Expected**: DOW index information
- **Widget Type**: KPI Cards
- **Tools Used**: google_search, market_summary_tool

## Stock Comparison Queries

### Direct Comparisons
- **Query**: "Compare Apple and Microsoft stocks"
- **Expected**: Table widget with AAPL vs MSFT side-by-side
- **Widget Type**: Table
- **Tools Used**: google_search

- **Query**: "AAPL vs MSFT - which is better?"
- **Expected**: Comparison table with metrics
- **Widget Type**: Table
- **Tools Used**: google_search

- **Query**: "Tesla vs Nvidia comparison"
- **Expected**: Table comparing TSLA and NVDA
- **Widget Type**: Table
- **Tools Used**: google_search

### ETF Comparisons
- **Query**: "Compare SCHD and VYM ETFs"
- **Expected**: Table comparing dividend ETFs
- **Widget Type**: Table
- **Tools Used**: google_search

- **Query**: "SCHD vs VYM - which dividend ETF is better?"
- **Expected**: Detailed ETF comparison
- **Widget Type**: Table
- **Tools Used**: google_search

- **Query**: "Show me dividend yield comparison between ETFs"
- **Expected**: Table with yield comparison
- **Widget Type**: Table
- **Tools Used**: google_search

### Sector Comparisons
- **Query**: "Compare tech stocks: Apple, Microsoft, Google"
- **Expected**: Table with tech company comparison
- **Widget Type**: Table
- **Tools Used**: google_search

## Trend & Performance Queries

### Price Trends
- **Query**: "Show me Apple's stock trend"
- **Expected**: Timeseries chart showing price movement
- **Widget Type**: Timeseries Chart
- **Tools Used**: google_search

- **Query**: "AAPL stock performance over 3 months"
- **Expected**: Chart with 3-month price history
- **Widget Type**: Timeseries Chart
- **Tools Used**: google_search

- **Query**: "Tesla stock historical performance"
- **Expected**: Chart showing TSLA price trend
- **Widget Type**: Timeseries Chart
- **Tools Used**: google_search

### Market Trends
- **Query**: "Show the S&P 500 trend for the year"
- **Expected**: Chart showing annual index performance
- **Widget Type**: Timeseries Chart
- **Tools Used**: google_search

- **Query**: "Tech sector performance trend"
- **Expected**: Chart showing tech industry trend
- **Widget Type**: Timeseries Chart
- **Tools Used**: google_search

## Market News Queries

### General Market News
- **Query**: "What's the latest market news?"
- **Expected**: Market headlines with timestamps
- **Widget Type**: Markdown (no widget needed)
- **Tools Used**: google_search, market_news_tool

- **Query**: "Tell me about today's market"
- **Expected**: Market summary with key news
- **Widget Type**: Markdown
- **Tools Used**: google_search, market_summary_tool, market_news_tool

- **Query**: "Market news today"
- **Expected**: Latest financial headlines
- **Widget Type**: Markdown
- **Tools Used**: google_search, market_news_tool

### Stock-Specific News
- **Query**: "What's the latest on Apple?"
- **Expected**: Recent AAPL news and updates
- **Widget Type**: Markdown
- **Tools Used**: google_search

- **Query**: "Tesla news and updates"
- **Expected**: Recent TSLA news
- **Widget Type**: Markdown
- **Tools Used**: google_search

- **Query**: "Microsoft earnings report"
- **Expected**: MSFT earnings information
- **Widget Type**: Markdown or KPI cards
- **Tools Used**: google_search

### Economic News
- **Query**: "What's happening with the Fed?"
- **Expected**: Latest Fed announcements and decisions
- **Widget Type**: Markdown
- **Tools Used**: google_search

- **Query**: "Interest rate news"
- **Expected**: Fed rate decision information
- **Widget Type**: Markdown
- **Tools Used**: google_search

- **Query**: "Inflation latest data"
- **Expected**: Recent inflation statistics
- **Widget Type**: Markdown or KPI cards
- **Tools Used**: google_search

## Combined Queries (Multiple Tools)

- **Query**: "AAPL is up today - show me the trend and compare with MSFT"
- **Expected**: Timeseries chart + table comparison
- **Widget Type**: Chart + Table (in separate widgets)
- **Tools Used**: google_search, multiple widget tools

- **Query**: "Market overview: S&P 500, top gainers, Apple price"
- **Expected**: KPI cards with multiple metrics
- **Widget Type**: KPI Cards
- **Tools Used**: google_search, market_summary_tool, stock_details_tool

- **Query**: "Compare dividend ETFs and show market news"
- **Expected**: Table widget + news headline response
- **Widget Type**: Table + Markdown
- **Tools Used**: google_search, market_news_tool

## Voice/Audio Test Queries

Try these queries using the Audio modality:

- "Apple stock price please"
- "How is the market doing today?"
- "Compare Tesla and Nvidia for me"
- "Show me the S and P five hundred"
- "What's the latest financial news?"
- "Tesla versus Toyota - which is better?"
- "Market trends for tech stocks"
- "Tell me about the dividend ETFs"

## Edge Cases & Special Queries

### Multi-Symbol Queries
- **Query**: "AAPL, MSFT, GOOGL, TSLA prices today"
- **Expected**: KPI cards or table with all 4 stocks
- **Widget Type**: Table (better for multiple)
- **Tools Used**: google_search

### Currency/International Queries
- **Query**: "EUR/USD exchange rate"
- **Expected**: Currency information
- **Widget Type**: KPI Cards
- **Tools Used**: google_search

- **Query**: "Bitcoin and Ethereum prices"
- **Expected**: Crypto prices in KPI cards
- **Widget Type**: KPI Cards
- **Tools Used**: google_search

### Commodity Queries
- **Query**: "Gold price today"
- **Expected**: Precious metals pricing
- **Widget Type**: KPI Cards
- **Tools Used**: google_search

- **Query**: "Oil and natural gas prices"
- **Expected**: Commodity pricing
- **Widget Type**: Table or KPI Cards
- **Tools Used**: google_search

### Sector/Industry Queries
- **Query**: "Technology sector performance"
- **Expected**: Sector overview
- **Widget Type**: Chart or KPI Cards
- **Tools Used**: google_search

- **Query**: "Healthcare stocks vs tech stocks"
- **Expected**: Sector comparison
- **Widget Type**: Table
- **Tools Used**: google_search

## Expected Widget Generation

### KPI Cards Widget Triggers
These keywords should trigger KPI cards:
- "price", "quote", "current", "today"
- "stock", "shares", "ticker"
- "market cap", "pe ratio", "dividend"
- "change", "up", "down", "percent"

### Table Widget Triggers
These keywords should trigger tables:
- "compare", "vs", "versus", "comparison"
- "ranking", "list", "top", "best"
- "multiple", "several", "two", "three"
- "competitors", "alternatives"

### Timeseries Chart Triggers
These keywords should trigger charts:
- "trend", "history", "performance"
- "movement", "growth", "decline"
- "3 months", "year", "5 years"
- "chart", "graph", "visual"

## Testing Workflow

### Step 1: Connect
1. Start backend: `uvicorn app.main:app --port 8090`
2. Open browser: http://localhost:8090
3. Verify connection shows "Connected"

### Step 2: Test Text Mode
1. Click "📝 Text" button (should be default)
2. Try queries from each category above
3. Verify widgets appear appropriately
4. Check transcript in right panel

### Step 3: Test Audio Mode
1. Click "🎤 Audio" button
2. Click "🎤 Start Audio" button
3. Allow microphone access
4. Speak test query
5. Listen for audio response
6. Verify widgets appear

### Step 4: Test Widget Accuracy
- Verify KPI cards show correct stock data
- Verify tables have proper columns/rows
- Verify charts show historical data
- Check widget JSON in browser console (F12)

### Step 5: Test Edge Cases
- Try queries with multiple stocks
- Try currency/crypto queries
- Try sector/industry queries
- Try combining different query types

## Debugging Tips

### Check Widget Triggers
1. Open browser console (F12)
2. Search for "route_widget" in logs
3. See which widget type was selected
4. Verify against widgets.yaml trigger keywords

### Check Search Results
1. Look for google_search results in response
2. Verify data accuracy
3. Check search relevance

### Check Agent Tools
1. Look for tool calls in agent logs
2. Verify tool parameters
3. Check return values

### Audio Debugging
- Check microphone permission in browser settings
- Verify microphone is working (test in another app)
- Check browser console for audio errors
- Try switching modalities and reconnecting

## Success Criteria

✅ Query correctly identifies information type
✅ Appropriate tool (google_search or data tool) is called
✅ Correct widget type is selected
✅ User gets readable response (no raw JSON)
✅ Widget displays data accurately
✅ Works in both TEXT and AUDIO modes
✅ Audio can be heard clearly
✅ Widgets render correctly on UI

## Performance Baselines

- Search latency: 500-2000ms
- Agent response time: 1-5s total
- Widget rendering: <100ms
- E2E response: 2-7s typical

Keep these in mind when testing!
