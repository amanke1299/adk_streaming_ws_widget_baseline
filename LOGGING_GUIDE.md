# Comprehensive Logging Guide

## Overview

The application now includes comprehensive logging throughout all layers of the application lifecycle, enabling detailed debugging, monitoring, and performance analysis.

## Logging Levels

| Level | Usage | Example |
|-------|-------|---------|
| **DEBUG** | Detailed diagnostic information | `logger.debug("Event received - type: turn_start")` |
| **INFO** | General informational messages | `logger.info("WebSocket connected: user_id=123")` |
| **WARNING** | Warning messages for potentially problematic situations | `logger.warning("Unsupported mime type")` |
| **ERROR** | Error messages for serious problems | `logger.error("Failed to start session")` |
| **CRITICAL** | Critical messages for very serious problems | (Not used - errors are logged as ERROR) |

## Logging Format

```
%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s] - %(message)s
```

**Example Output:**
```
2025-01-08 14:32:15 - app.main - INFO - [websocket_endpoint] - WebSocket connected: user_id=123, response_modality=AUDIO
2025-01-08 14:32:15 - app.main - DEBUG - [start_agent_session] - Starting agent session...
```

## Application Lifecycle Logging

### 1. Application Startup

```
2025-01-08 14:32:10 - app.main - INFO - ================================================================================
2025-01-08 14:32:10 - app.main - INFO - APPLICATION STARTUP
2025-01-08 14:32:10 - app.main - INFO - Timestamp: 2025-01-08T14:32:10.123456
2025-01-08 14:32:10 - app.main - INFO - App Name: adk-streaming-ws-widget
2025-01-08 14:32:10 - app.main - INFO - ================================================================================
2025-01-08 14:32:10 - app.main - INFO - Static directory: /path/to/static
2025-01-08 14:32:10 - app.main - DEBUG - Initializing InMemorySessionService...
2025-01-08 14:32:10 - app.main - DEBUG - InMemorySessionService initialized
2025-01-08 14:32:10 - app.main - DEBUG - Initializing Runner with agent: root_agent, model: gemini-2.0-flash-exp
2025-01-08 14:32:10 - app.main - INFO - Runner initialized successfully with 7 tools
```

### 2. WebSocket Connection

```
2025-01-08 14:32:15 - app.main - INFO - ================================================================================
2025-01-08 14:32:15 - app.main - INFO - WebSocket connected: user_id=456, response_modality=TEXT
2025-01-08 14:32:15 - app.main - INFO - ================================================================================
2025-01-08 14:32:15 - app.main - INFO - Starting agent session - user_id: 456, response_modality: TEXT
2025-01-08 14:32:15 - app.main - DEBUG - Retrieving or creating session - session_id: adk-streaming-ws-widget_456
2025-01-08 14:32:15 - app.main - DEBUG - Existing session retrieved - session_id: sess_xyz123
2025-01-08 14:32:15 - app.main - DEBUG - Model: gemini-2.0-flash-exp, is_native_audio: False
2025-01-08 14:32:15 - app.main - INFO - Response modality resolved to: TEXT
```

### 3. Turn Processing

```
2025-01-08 14:32:20 - app.main - DEBUG - Received message - mime_type: text/plain, data_length: 45
2025-01-08 14:32:20 - app.main - INFO - New turn started - turn_id: turn_abc123, input_modality: TEXT
2025-01-08 14:32:20 - app.main - DEBUG - Processing text message - length: 45
2025-01-08 14:32:21 - app.main - DEBUG - Event received - type: unknown, partial: False
2025-01-08 14:32:21 - app.main - DEBUG - Sending text chunk - turn_id: turn_abc123, length: 12
2025-01-08 14:32:22 - app.main - INFO - Widget routing - mode: WIDGET, widget_type: kpi_cards
2025-01-08 14:32:22 - app.main - INFO - Widget built - type: kpi_cards
2025-01-08 14:32:22 - app.main - INFO - Turn complete - turn_id: turn_abc123, has_widget: True
2025-01-08 14:32:22 - app.main - DEBUG - Sending widget - widget_type: kpi_cards, turn_id: turn_abc123
```

### 4. Tool Execution

```
2025-01-08 14:32:21 - agent.ui_state_callbacks - DEBUG - Tool executed - name: route_widget, args: {...}
2025-01-08 14:32:21 - agent.ui_state_callbacks - INFO - Widget routing - mode: WIDGET, widget_type: table
2025-01-08 14:32:21 - ui.field_extractor - INFO - Extracting widget fields - widget_type: table, text_length: 156
2025-01-08 14:32:21 - ui.field_extractor - DEBUG - Markdown table extracted - columns: 3, rows: 5
2025-01-08 14:32:21 - ui.widget_builder - INFO - Building widget - widget_type: table, fields_count: 2
2025-01-08 14:32:21 - ui.widget_builder - DEBUG - Widget rendered successfully - size: 342 bytes
2025-01-08 14:32:21 - agent.ui_state_callbacks - INFO - Widget built - type: table
```

### 5. WebSocket Disconnection

```
2025-01-08 14:35:10 - app.main - INFO - WebSocket disconnected: user_id=456
2025-01-08 14:35:10 - app.main - INFO - Cleaning up WebSocket: user_id=456
2025-01-08 14:35:10 - app.main - INFO - WebSocket cleanup complete: user_id=456
2025-01-08 14:35:10 - app.main - INFO - ================================================================================
```

## By Layer

### Backend (app/main.py)

**Connection Lifecycle:**
- Connection establishment
- Session creation
- Turn state initialization
- Message sending/receiving
- Keepalive pings
- Error handling
- Connection cleanup

**Log Examples:**
```python
logger.info(f"WebSocket connected: user_id={user_id_str}, response_modality={response_modality}")
logger.debug(f"Sending text chunk - turn_id: {turn_id}, length: {len(txt)}")
logger.error(f"Failed to start agent session: {e}", exc_info=True)
```

### Agent Callbacks (agent/ui_state_callbacks.py)

**Tool Execution:**
- Tool execution events
- Widget routing decisions
- Field extraction results
- Widget building completion

**Log Examples:**
```python
logger.info(f"Widget routing - mode: {mode}, widget_type: {widget_type}")
logger.debug(f"Tool executed - name: {tool_name}, args: {args}")
```

### Widget Routing (ui/widget_router.py)

**Widget Selection:**
- Keyword matching scores
- Selected widget type
- Fallback to MARKDOWN

**Log Examples:**
```python
logger.info(f"Widget selected - type: {best}, match_score: {best_score}")
logger.debug("No widget match found, using MARKDOWN mode")
```

### Field Extraction (ui/field_extractor.py)

**Data Extraction:**
- KPI extraction counts
- Table structure discovery
- Timeseries point extraction
- Field assembly

**Log Examples:**
```python
logger.debug(f"KPIs extracted - count: {len(kpis)}")
logger.debug(f"Markdown table extracted - columns: {len(header)}, rows: {len(rows)}")
```

### Widget Building (ui/widget_builder.py)

**Widget Rendering:**
- Widget type validation
- Template rendering
- Final payload generation

**Log Examples:**
```python
logger.info(f"Building widget - widget_type: {widget_type}, fields_count: {len(extracted_fields)}")
logger.debug(f"Widget rendered successfully - size: {str(len(str(rendered)))} bytes")
```

## Debugging Common Issues

### Issue: Connection Drops After 30 Seconds

**Look for:**
```
DEBUG - Sent keepalive ping
DEBUG - Sent keepalive ping
ERROR - WebSocket error: Connection closed
```

**Solution:** Check if keepalive function is running and if network supports long-lived connections.

### Issue: Widget Not Generated

**Look for:**
```
DEBUG - No widget match found, using MARKDOWN mode
```

**Solution:** Check if answer contains expected trigger keywords. Review `ui/widgets.yaml` for keyword definitions.

### Issue: Agent Session Fails

**Look for:**
```
ERROR - Failed to start agent session: [error details]
```

**Solution:** Check:
1. Model name is valid (should be `gemini-2.0-flash-exp` or similar)
2. API key is set correctly
3. Session service is initialized

### Issue: Message Processing Slow

**Look for:**
```
INFO - Turn complete - turn_id: turn_xyz, has_widget: True
DEBUG - Widget rendered successfully - size: 2048 bytes
```

**Compare timestamps:** Time between "Turn complete" and "Widget rendered" shows rendering time. Large payload sizes may indicate excessive data.

## Monitoring in Production

### Real-time Log Monitoring

```bash
# Follow logs in real-time
tail -f server.log | grep INFO

# Watch for errors
tail -f server.log | grep ERROR

# Track specific user
tail -f server.log | grep "user_id=123"

# Monitor turn completion
tail -f server.log | grep "Turn complete"
```

### Log Analysis

```bash
# Count connections
grep "WebSocket connected" server.log | wc -l

# Find slow turns (>2 seconds)
grep "Turn complete" server.log | \
  awk '{print $2}' | \
  sort | uniq -c | sort -rn | head -20

# Identify common errors
grep ERROR server.log | cut -d'-' -f4- | sort | uniq -c | sort -rn

# Widget success rate
echo "Total turns: $(grep 'Turn complete' server.log | wc -l)"
echo "Widget turns: $(grep 'has_widget: True' server.log | wc -l)"
```

### Performance Metrics

**Extract from logs:**
```bash
# Average turn completion time
grep "Turn complete" server.log | \
  awk '{gsub(/.*:/, ""); print $1}' | \
  sort -n | \
  awk '{sum+=$1; count++} END {print "Average:", sum/count, "seconds"}'

# Widget type distribution
grep "Widget selected" server.log | \
  awk '{print $NF}' | \
  sort | uniq -c | sort -rn

# Error distribution
grep ERROR server.log | \
  sed 's/.*ERROR - //' | \
  awk -F':' '{print $1}' | \
  sort | uniq -c | sort -rn
```

## Configuration

### Log Level Control

**In app/main.py (line ~35):**
```python
logging.basicConfig(
    level=logging.DEBUG,  # Change to INFO, WARNING, ERROR as needed
    format='%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
```

**Set at Runtime:**
```bash
# Set environment variable (if supported)
export LOG_LEVEL=DEBUG
```

### Log Output Destination

**File Output (add to basicConfig):**
```python
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()  # Also to console
    ]
)
```

**File Output with Rotation:**
```python
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'app.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
logging.getLogger().addHandler(handler)
```

## Best Practices

### 1. Use Appropriate Log Levels
- **DEBUG**: Detailed state information, loop iterations
- **INFO**: Important lifecycle events, state changes
- **WARNING**: Unexpected but recoverable situations
- **ERROR**: Errors that need investigation

### 2. Include Context in Log Messages
✅ Good: `logger.info(f"Widget built - type: {widget_type}, turn_id: {turn_id}")`
❌ Bad: `logger.info("Widget built")`

### 3. Use exc_info=True for Exceptions
✅ Good: `logger.error(f"Error: {e}", exc_info=True)`
❌ Bad: `logger.error(f"Error: {e}")`

### 4. Avoid Logging Sensitive Data
❌ Bad: `logger.debug(f"API Key: {api_key}")`
✅ Good: `logger.debug(f"API request sent to {endpoint}")`

### 5. Log at Entry and Exit of Functions
✅ Good:
```python
def process_message(msg):
    logger.debug(f"Starting message processing - msg_type: {msg.type}")
    try:
        result = _process(msg)
        logger.debug(f"Message processed successfully")
        return result
    except Exception as e:
        logger.error(f"Message processing failed: {e}", exc_info=True)
        raise
```

## Troubleshooting Logs

### Log Shows "DEBUG" But Nothing Appears
- Check log level is set to DEBUG or lower
- Verify logger name matches: `logging.getLogger(__name__)`
- Check if logs are being written to file instead of console

### Too Many Logs (Performance Impact)
- Increase log level to INFO or WARNING
- Add filters to exclude verbose modules
- Implement log sampling for high-frequency events

### Logs Not Appearing in Real-Time
- Check if output is buffered: `python -u app.py`
- Flush logs explicitly: `logger.handlers[0].flush()`
- Use `tail -F` instead of `tail -f` for file following

## Integration with Monitoring Tools

The logs can be integrated with:
- **ELK Stack** (Elasticsearch, Logstash, Kibana)
- **Splunk** - Enterprise log management
- **DataDog** - Infrastructure monitoring
- **CloudWatch** - AWS log aggregation
- **Stackdriver** - Google Cloud logging

**Example for CloudWatch:**
```python
import watchtower
logging.getLogger().addHandler(
    watchtower.CloudWatchLogHandler()
)
```

## Summary

The application now provides:
✅ Comprehensive logging at all lifecycle stages
✅ Detailed debug information for troubleshooting
✅ Performance insights through structured logs
✅ Error tracking with full context
✅ Real-time monitoring capabilities
✅ Easy log analysis for optimization
