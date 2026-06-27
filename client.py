import asyncio
import json
import websockets

async def simulate_client_b():
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
        # 1. Identity yourself immediately upon connecting
        await websocket.send(json.dumps({"register_as": "Server_B"}))
        print("Registered as Server_B")

        # 2. Send a 1:1 targeted message to "Server_C"
        routing_payload = {
            "target": "Server_C",
            "message": "Hey Server C, this is a private message from B!"
        }
        await websocket.send(json.dumps(routing_payload))

        # 3. Listen for incoming 1:1 messages routed to you
        async for raw_message in websocket:
            data = json.loads(raw_message)
            if "error" in data:
                print(f"Error from Server: {data['error']}")
            else:
                print(f"New Message from '{data['from']}': {data['message']}")

if __name__ == "__main__":
    asyncio.run(simulate_client_b())