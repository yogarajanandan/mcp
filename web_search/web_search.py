#!/usr/bin/env python3
"""
DuckDuckGo Web Search MCP Server

A Model Context Protocol (MCP) server that provides web search functionality
using DuckDuckGo's free search API. No API keys required.

Usage:
    python duckduckgo_mcp_server.py
    
Or with uvx:
    uvx --from . duckduckgo-mcp-server
"""

import asyncio
import json
from typing import Any

from ddgs import DDGS
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent


# Create MCP server instance
app = Server("duckduckgo-search")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools - web search via DuckDuckGo."""
    return [
        Tool(
            name="web_search",
            description=(
                "Search the web using DuckDuckGo. Returns a list of search results "
                "with titles, URLs, and snippets. Use this to find relevant web pages "
                "about any topic. No API key required."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query string"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results to return (default: 5, max: 20)",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 20
                    }
                },
                "required": ["query"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls - execute web search."""
    if name != "web_search":
        raise ValueError(f"Unknown tool: {name}")
    
    query = arguments.get("query")
    if not query:
        raise ValueError("Missing required argument: query")
    
    max_results = arguments.get("max_results", 5)
    max_results = min(max(max_results, 1), 20)  # Clamp between 1 and 20
    
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        formatted_results = []
        for i, result in enumerate(results, 1):
            formatted_results.append({
                "position": i,
                "title": result.get("title", ""),
                "url": result.get("href", ""),
                "snippet": result.get("body", "")
            })

        result_text = json.dumps(formatted_results, indent=2)
        
        return [
            TextContent(
                type="text",
                text=result_text
            )
        ]
    
    except Exception as e:
        error_msg = json.dumps({
            "error": f"Search failed: {str(e)}",
            "query": query
        })
        return [
            TextContent(
                type="text",
                text=error_msg
            )
        ]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())