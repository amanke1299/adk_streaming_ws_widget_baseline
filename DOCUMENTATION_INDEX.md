# Project Documentation Index

Welcome to the ADK Streaming WebSocket + Widgets project documentation. This index helps you navigate all available documentation.

## 📋 Documentation Files

### Core Architecture & Design

1. **[COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md)** ⭐ **START HERE**
   - 1431 lines of comprehensive documentation
   - System overview and key features
   - Complete architecture layers (Presentation, Communication, Application, AI, UI State)
   - Detailed application lifecycle with diagrams
   - Complete data flow and message protocols
   - Component details for all modules
   - WebSocket protocol specifications
   - Widget system documentation
   - Logging and monitoring guide
   - Deployment instructions
   - Troubleshooting guide

### Quick Reference Guides

2. **[TECHNICAL_ARCHITECTURE.md](TECHNICAL_ARCHITECTURE.md)**
   - High-level system design
   - Module relationships and dependencies
   - Technology stack overview

3. **[DEVELOPER_QUICKREF.md](DEVELOPER_QUICKREF.md)**
   - Quick start guide
   - Common development tasks
   - Code snippets

### Feature Documentation

4. **[UI_ENHANCEMENTS.md](UI_ENHANCEMENTS.md)**
   - Multi-modal UI features (TEXT/AUDIO)
   - Audio capture and playback implementation
   - UI state management

5. **[UI_QUICKSTART.md](UI_QUICKSTART.md)**
   - Frontend setup guide
   - Running the application
   - Testing the UI

6. **[AGENT_CONFIGURATION_REFERENCE.md](AGENT_CONFIGURATION_REFERENCE.md)**
   - Agent setup and configuration
   - Tool definitions
   - Prompt engineering

7. **[MARKET_AGENT_GUIDE.md](MARKET_AGENT_GUIDE.md)**
   - Market data integration
   - Financial tools
   - Market query handling

### Logging & Monitoring

8. **[LOGGING_GUIDE.md](LOGGING_GUIDE.md)**
   - Comprehensive logging setup
   - Logging at each layer
   - Configuration options

9. **[LOGGING_SUMMARY.md](LOGGING_SUMMARY.md)**
   - Logging implementation summary
   - Quick logging reference

### Enhancement History

10. **[ENHANCEMENT_SUMMARY.md](ENHANCEMENT_SUMMARY.md)**
    - Recent changes and improvements
    - Feature additions
    - Bug fixes

### Sample Queries

11. **[SAMPLE_TEST_QUERIES.md](SAMPLE_TEST_QUERIES.md)**
    - Example user queries
    - Expected responses
    - Testing scenarios

---

## 🎯 How to Use This Documentation

### For New Developers
1. Start with [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md) - System Overview section
2. Read [UI_QUICKSTART.md](UI_QUICKSTART.md) to get the app running
3. Review [DEVELOPER_QUICKREF.md](DEVELOPER_QUICKREF.md) for common tasks

### For Understanding the Application Flow
1. Read [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md) - Application Lifecycle section
2. Study the data flow diagrams in the Data Flow section
3. Reference the message protocol in WebSocket Protocol section

### For Understanding Widget Generation
1. Review the Widget System section in [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md)
2. Check [MARKET_AGENT_GUIDE.md](MARKET_AGENT_GUIDE.md) for market data context
3. See [SAMPLE_TEST_QUERIES.md](SAMPLE_TEST_QUERIES.md) for widget examples

### For Logging & Debugging
1. Read [LOGGING_GUIDE.md](LOGGING_GUIDE.md) for logging setup
2. Reference logging points in [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md) - Logging section
3. Check [LOGGING_SUMMARY.md](LOGGING_SUMMARY.md) for quick reference

### For Deployment
1. Follow [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md) - Deployment section
2. Check Prerequisites and Installation steps
3. Review System Requirements and Performance Tuning

---

## 📊 Architecture Layers Overview

### From [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md):

**Presentation Layer** (Frontend)
- `static/index.html` - Main UI
- `static/js/app.js` - Core client logic
- `static/js/audio-*.js` - Audio handling

**Communication Layer** (WebSocket)
- `app/main.py` - WebSocket endpoint and message routing
- 8+ message types with JSON protocol

**Application Layer** (Backend)
- `app/main.py` - FastAPI application and session management
- 3 concurrent async tasks per connection

**AI Agent Layer** (LLM)
- `google_search_agent/agent.py` - LLM agent configuration
- 7 available tools
- Market data integration

**UI State Management Layer**
- `agent/ui_state_callbacks.py` - State capture after tool execution
- Widget payload propagation

**Widget System Layer**
- `ui/widget_router.py` - Keyword-based widget selection
- `ui/field_extractor.py` - Data extraction from text
- `ui/widget_builder.py` - Template rendering
- `ui/widgets.yaml` - Widget definitions (3 types)

---

## 🔄 Application Lifecycle Summary

From [COMPREHENSIVE_ARCHITECTURE.md](COMPREHENSIVE_ARCHITECTURE.md):

1. **Startup Phase** - Server initialization with tools and session service
2. **Connection Phase** - WebSocket handshake and session creation
3. **Query Processing Phase** - User input → Google Search → Widget routing
4. **Response Streaming Phase** - LLM streaming with state merging
5. **Widget Delivery Phase** - Widget JSON sent at turn completion
6. **Turn Reset Phase** - Cleanup for next query
7. **Disconnect Phase** - Graceful resource cleanup

---

## 📊 Key Metrics

- **Total Lines of Code:** ~1,500+
- **Backend Modules:** 6
- **Frontend Scripts:** 5
- **Widget Types:** 3 (kpi_cards, table, timeseries_chart)
- **Available Tools:** 7
- **Concurrent Tasks:** 3 per connection
- **Message Types:** 8+
- **Logging Points:** 20+

---

## 🚀 Quick Start

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with GOOGLE_API_KEY

# Run
uvicorn app.main:app --port 8090

# Access
# Open http://localhost:8090
```

---

## 📝 File Organization

```
Documentation/
├── COMPREHENSIVE_ARCHITECTURE.md (1431 lines) ⭐ Main reference
├── TECHNICAL_ARCHITECTURE.md
├── DEVELOPER_QUICKREF.md
├── UI_ENHANCEMENTS.md
├── UI_QUICKSTART.md
├── AGENT_CONFIGURATION_REFERENCE.md
├── MARKET_AGENT_GUIDE.md
├── LOGGING_GUIDE.md
├── LOGGING_SUMMARY.md
├── ENHANCEMENT_SUMMARY.md
├── SAMPLE_TEST_QUERIES.md
└── README.md (this file)
```

---

## ✅ Documentation Completeness Checklist

- ✅ System architecture and design patterns
- ✅ All 6 architecture layers documented
- ✅ Complete application lifecycle with phases
- ✅ Data flow diagrams and message protocols
- ✅ All component details (backend + frontend)
- ✅ WebSocket protocol specifications
- ✅ Widget system (3 types, routing, extraction, building)
- ✅ Logging configuration and monitoring
- ✅ Deployment instructions (local, production, Docker)
- ✅ Troubleshooting guide
- ✅ API reference
- ✅ Quick reference for developers

---

## 🤝 Contributing

When making changes to the codebase:
1. Update relevant documentation files
2. Add logging points as needed
3. Document new message types or API changes
4. Update ENHANCEMENT_SUMMARY.md
5. Add test queries to SAMPLE_TEST_QUERIES.md

---

## 📞 Support

For questions about:
- **Architecture:** See COMPREHENSIVE_ARCHITECTURE.md
- **Development:** See DEVELOPER_QUICKREF.md
- **UI/Frontend:** See UI_QUICKSTART.md
- **Agents/Tools:** See AGENT_CONFIGURATION_REFERENCE.md
- **Logging:** See LOGGING_GUIDE.md
- **Deployment:** See COMPREHENSIVE_ARCHITECTURE.md - Deployment section

---

**Last Updated:** January 8, 2026  
**Status:** Complete  
**Version:** 1.0
