import asyncio
import logging
from datetime import datetime
from typing import Any

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import database
from middleware import RequestLogger
from websocket_manager import ConnectionManager
import json

logging.basicConfig(level=logging.INFO)

app = FastAPI()
app.add_middleware(RequestLogger)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

manager = ConnectionManager()


@app.on_event("startup")
def startup():
    database.init_db()


@app.get("/", response_class=HTMLResponse)
def get_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health() -> Any:
    return JSONResponse({"status": "Chat server running"})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    # Accept connection and validate username
    await websocket.accept()
    username = websocket.query_params.get("username")
    if not username:
        await websocket.close(code=1008)
        return

    # Track connection in manager
    await manager.connect(websocket, username)

    # Send last 20 messages history (run DB work off the event loop)
    loop = asyncio.get_event_loop()
    try:
        history = await loop.run_in_executor(None, database.get_last_messages_sync, 20)
        try:
            await websocket.send_json({"type": "history", "messages": history})
        except Exception:
            # ignore send errors for history
            pass
    except Exception:
        # If history retrieval fails, continue without blocking the connection
        logging.exception("Failed to load message history")

    # Notify others about join (best-effort)
    try:
        await manager.broadcast_json({"type": "notification", "message": f"{username} joined the chat"})
    except Exception:
        pass

    try:
        while True:
            try:
                data_text = await websocket.receive_text()
            except WebSocketDisconnect:
                raise
            except Exception:
                # Some errors (network blips) — break and cleanup
                break

            # attempt to parse as JSON for control events (e.g., typing)
            parsed = None
            try:
                parsed = json.loads(data_text)
            except Exception:
                parsed = None

            if isinstance(parsed, dict) and parsed.get("type") == "typing":
                status = bool(parsed.get("status", False))
                payload = {"type": "typing", "username": username, "status": status}
                try:
                    await manager.broadcast_json_except(payload, websocket)
                except Exception:
                    pass
                continue

            # treat as plain chat message
            timestamp = datetime.utcnow().isoformat() + "Z"
            payload = {"type": "message", "username": username, "message": data_text, "timestamp": timestamp}
            try:
                await manager.broadcast_json(payload)
            except Exception:
                # If broadcast fails for some clients, continue — manager will prune failed sockets
                pass

            # Save message in background thread (fire-and-forget)
            try:
                loop.run_in_executor(None, database.save_message_sync, username, data_text, timestamp)
            except Exception:
                logging.exception("Failed to schedule message save")
    except WebSocketDisconnect:
        # client disconnected normally
        pass
    except Exception:
        logging.exception("Unexpected websocket error")
    finally:
        # Ensure we always remove the connection and notify others
        try:
            manager.disconnect(websocket)
        except Exception:
            pass
        try:
            await manager.broadcast_json({"type": "notification", "message": f"{username} left the chat"})
        except Exception:
            pass
