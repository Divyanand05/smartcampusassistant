"""
MCP Handler - Model Context Protocol Server
Exposes campus tools over the MCP JSON-RPC protocol.
"""

import json
from services import CampusService

def handle_request(request: dict) -> dict:
    method = request.get("method")
    params = request.get("params", {})
    
    if method == "initialize":
        return {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "Smart-Campus", "version": "2.1.0"}
        }

    if method == "tools/list":
        return {
            "tools": [
                {"name": "get_next_class", "description": "Fetch student schedule.", "inputSchema": {"type": "object", "properties": {"student_id": {"type": "string"}}, "required": ["student_id"]}},
                {"name": "book_room", "description": "Reserve a room.", "inputSchema": {"type": "object", "properties": {"room_id": {"type": "string"}}, "required": ["room_id"]}},
                {"name": "find_location", "description": "Find a building location.", "inputSchema": {"type": "object", "properties": {"place_name": {"type": "string"}}, "required": ["place_name"]}},
                {"name": "get_campus_events", "description": "List upcoming events.", "inputSchema": {"type": "object"}},
                {"name": "resolve_query", "description": "Natural language query handler.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "student_id": {"type": "string"}}, "required": ["query", "student_id"]}}
            ]
        }

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        sid = args.get("student_id", "STU_001")
        
        if name == "get_next_class": res = CampusService.get_next_class(sid)
        elif name == "book_room": res = CampusService.book_room(sid, args.get("room_id", "LAB_101"))
        elif name == "find_location": res = CampusService.find_location(args.get("place_name"))
        elif name == "get_campus_events": res = CampusService.get_events()
        elif name == "resolve_query": res = CampusService.resolve_query(args.get("query"), sid)
        else: res = "Error: Tool not found."
        
        return {"content": [{"type": "text", "text": str(res)}]}

    return {}
