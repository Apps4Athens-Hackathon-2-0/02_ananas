# AGENT Module

## Quick Overview
The AI agent orchestrator that uses Google Gemini to coordinate tool usage and information gathering.

## How It Works
The `InformationAgent` class receives user queries, processes them with Gemini's function calling, executes the appropriate tools, and returns comprehensive responses.

## Key Components

### `agent.py`
Main agent implementation with:
- **Query Processing**: Natural language understanding
- **Tool Orchestration**: Decides which tools to call
- **Response Synthesis**: Combines results into coherent answers

### `tools/`
Tool definitions and implementations:
- `search_tools.py` - Defines 7 specialized search tools
- Each tool has a description and parameter schema for Gemini

### `model/`
Model configuration:
- `modelprovider.py` - Gemini client setup with streaming

## Usage

```python
from AI_SLOP.AGENT import create_agent

agent = create_agent()
result = agent.process_query("What's the weather in Athens?")
print(result["response"])
```

## Technical Details

**Model**: `gemini-2.5-flash-lite` (optimized for speed)
**Function Calling**: Uses Gemini's native tool calling
**Max Iterations**: 5 rounds of tool calling per query
**Temperature**: 0.7 for balanced responses

## Tools Available

1. **google_search** - General web search
2. **search_weather** - Weather information
3. **search_events** - Event discovery
4. **search_traffic_info** - Traffic and road conditions
5. **search_laikes** - Street market schedules
6. **resolve_location_name** - Location resolution
7. **fallback_api_search** - Deep web search when needed

## Architecture

```
User Query
    ↓
Agent.process_query()
    ↓
Gemini analyzes query
    ↓
Selects appropriate tools
    ↓
Executes tool functions
    ↓
Aggregates results
    ↓
Returns formatted response
```

See [parent README](../README.md) for full documentation.
