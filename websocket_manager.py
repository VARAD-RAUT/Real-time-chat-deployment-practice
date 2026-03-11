from typing import List, Dict
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.active: List[Dict] = []

    async def connect(self, websocket: WebSocket, username: str):
        self.active.append({"ws": websocket, "username": username})

    def disconnect(self, websocket: WebSocket):
        self.active = [c for c in self.active if c["ws"] is not websocket]

    async def broadcast_json(self, data: Dict):
        to_remove = []
        for c in self.active:
            ws = c["ws"]
            try:
                await ws.send_json(data)
            except Exception:
                to_remove.append(ws)
        for ws in to_remove:
            self.disconnect(ws)

    async def broadcast_json_except(self, data: Dict, exclude_ws):
        """Broadcast JSON to all connected clients except the websocket `exclude_ws`."""
        to_remove = []
        for c in self.active:
            ws = c["ws"]
            if ws is exclude_ws:
                continue
            try:
                await ws.send_json(data)
            except Exception:
                to_remove.append(ws)
        for ws in to_remove:
            self.disconnect(ws)
