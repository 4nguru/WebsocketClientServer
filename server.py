import asyncio
import json
import websockets

ACTIVE_MAPPING = {}
async def handle_connection(websocket):
    try:
        registration_message = await websocket.recv()
        data = json.loads(registration_message)

        if "register_as" not in data:
            await websocket.send(json.dumps({"error": "Registration Required Send {'register_as': 'your_id'}"}))
            await websocket.close()
            return

        client_id = data["register_as"]
        ACTIVE_MAPPING[client_id] = websocket
        print(f"Registered Client '{client_id}' is online.")

        async for raw_message in websocket:
            try:
                payload = json.loads(raw_message)
                target = payload.get("target")
                message_body = payload.get("message")

                print(f"Message from client '{client_id}' to '{target}' : '{message_body}'")
                if target in ACTIVE_MAPPING:
                    target_websocket = ACTIVE_MAPPING[target]

                    forward_payload = {
                        "from": client_id,
                        "message" : message_body
                    }

                    await websocket.send(target_websocket, forward_payload)

                else:
                    # Notify the sender that the target is offline (like WhatsApp's single checkmark)
                    error_payload = {"error": f"Client '{target}' is offline or non-existent."}
                    await websocket.send(json.dumps(error_payload))

            except json.JSONDecodeError:
                await websocket.send(json.dumps({"error": "Invalid JSON format. from {client_id}"}))

            finally:
            # 3. Cleanup Phase
                if client_id in ACTIVE_MAPPING:
                    del ACTIVE_MAPPING[client_id]
                    print(f"[DISCONNECTED] Client '{client_id}' went offline.")

    except websockets.exceptions.ConnectionClosed:
        pass

async def main():
    async with websockets.serve(handle_connection, "0.0.0.0", 8765):
        print("Routing server running on port 8765")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())