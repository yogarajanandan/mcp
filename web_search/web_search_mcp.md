# DuckDuckGo Web Search MCP Server

A Model Context Protocol (MCP) server that provides web search functionality using DuckDuckGo's free search API.

## Features

- 🔍 Web search via DuckDuckGo (no API key required)
- 🚀 Fast and reliable search results
- 📦 Easy to integrate with any MCP client
- 🆓 Completely free - no rate limits or API keys

## Installation

```bash
# Install dependencies
pip install ddgs mcp

# Or with uv
uv pip install ddgs mcp
```

## Usage

### As a Standalone Server

```bash
python duckduckgo_mcp_server.py
```

### With MCP Client

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="python",
    args=["duckduckgo_mcp_server.py"]
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        
        # Call web_search tool
        result = await session.call_tool(
            "web_search",
            arguments={"query": "Python programming", "max_results": 5}
        )
        print(result)
```

### With Claude Desktop

Add to your Claude Desktop config (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "duckduckgo-search": {
      "command": "python",
      "args": ["/path/to/duckduckgo_mcp_server.py"]
    }
  }
}
```

## Available Tools

### `web_search`

Search the web using DuckDuckGo.

**Parameters:**
- `query` (string, required): The search query
- `max_results` (integer, optional): Maximum number of results to return (default: 5, max: 20)

**Returns:**
JSON array of search results with:
- `position`: Result position (1-indexed)
- `title`: Page title
- `url`: Page URL
- `snippet`: Text snippet from the page

**Example:**

```json
{
  "query": "Python async programming",
  "max_results": 3
}
```

**Response:**

```json
[
  {
    "position": 1,
    "title": "Async IO in Python: A Complete Walkthrough",
    "url": "https://realpython.com/async-io-python/",
    "snippet": "Async IO is a concurrent programming design that has received dedicated support in Python..."
  },
  {
    "position": 2,
    "title": "asyncio — Asynchronous I/O - Python documentation",
    "url": "https://docs.python.org/3/library/asyncio.html",
    "snippet": "asyncio is a library to write concurrent code using the async/await syntax..."
  }
]
```

## How It Works

1. Receives search requests via MCP protocol
2. Uses DuckDuckGo's HTML search (via `ddgs` library)
3. Formats results as structured JSON
4. Returns results through MCP protocol

## Architecture

```
MCP Client
    │
    ├─> web_search(query, max_results)
    │
    v
DuckDuckGo MCP Server
    │
    ├─> DDGS.text(query, max_results)
    │
    v
DuckDuckGo API
    │
    v
[Search Results]
```

## Advantages Over Other Search Solutions

- **No API Keys**: Unlike Google, Bing, or Brave Search APIs
- **No Rate Limits**: DuckDuckGo doesn't enforce strict rate limits
- **Privacy-Focused**: No tracking or user profiling
- **Simple Integration**: Standard MCP protocol
- **Reliable**: DuckDuckGo has high uptime and fast responses

## Testing

```bash
# Test the server directly
echo '{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "web_search", "arguments": {"query": "test", "max_results": 3}}, "id": 1}' | python duckduckgo_mcp_server.py
```

## License

MIT

## Contributing

This is a standalone MCP server designed to be used with the AI Assistant project or any other MCP-compatible client. Feel free to use it in your own projects!
