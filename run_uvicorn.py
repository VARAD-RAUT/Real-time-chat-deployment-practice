import os
import uvicorn


def main():
    # Ensure cwd is the chat-app folder so static/template paths resolve
    base = os.path.dirname(__file__)
    os.chdir(base)
    port = int(os.getenv("PORT", "10000"))
    # Enable proxy headers so Render (and other proxies) forward client info
    # and enable WebSocket keep-alive pings so reverse proxies don't drop idle
    # websocket connections. Adjust intervals as needed for your host.
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        log_level="info",
        proxy_headers=True,
        forwarded_allow_ips="*",
        ws_ping_interval=20,
        ws_ping_timeout=30,
    )


if __name__ == "__main__":
    main()
