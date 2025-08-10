import asyncio
import websockets

async def test_ws():
    uri = "ws://127.0.0.1:8080/ws"  # Match Rust server address
    async with websockets.connect(uri) as websocket:
        print("Connected to WebSocket")

        await websocket.send("Hello from Python!")
        print("Sent message")

        reply = await websocket.recv()
        print(f"Got reply: {reply}")

asyncio.run(test_ws())
