from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as redis
import json
from typing import Dict
import asyncio

app = FastAPI(title="LoadLink Tracking Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_client = redis.from_url("redis://localhost:6379", decode_responses=True)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
    
    async def send_location_update(self, client_id: str, location_data: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(location_data)

manager = ConnectionManager()

@app.websocket("/ws/tracking/{transporter_id}")
async def websocket_endpoint(websocket: WebSocket, transporter_id: str):
    await manager.connect(websocket, transporter_id)
    try:
        while True:
            data = await websocket.receive_json()
            
            # Store in Redis with expiration
            key = f"location:{transporter_id}"
            await redis_client.setex(key, 300, json.dumps(data))
            
            # Publish to subscribers (shippers watching this load)
            load_key = f"load:transporter:{transporter_id}"
            load_ids = await redis_client.smembers(load_key)
            
            for load_id in load_ids:
                await redis_client.publish(
                    f"tracking:{load_id}",
                    json.dumps({
                        "transporter_id": transporter_id,
                        "location": data,
                        "timestamp": data.get("timestamp")
                    })
                )
            
    except WebSocketDisconnect:
        manager.disconnect(transporter_id)

@app.get("/api/v1/tracking/{transporter_id}/latest")
async def get_latest_location(transporter_id: str):
    """Get latest location for a transporter"""
    key = f"location:{transporter_id}"
    location = await redis_client.get(key)
    if location:
        return json.loads(location)
    return {"error": "Location not found"}

@app.get("/api/v1/tracking/load/{load_id}")
async def subscribe_to_load(load_id: str):
    """SSE endpoint for load tracking"""
    async def event_generator():
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f"tracking:{load_id}")
        
        try:
            async for message in pubsub.listen():
                if message['type'] == 'message':
                    yield f"data: {message['data']}\n\n"
        finally:
            await pubsub.unsubscribe(f"tracking:{load_id}")
    
    from fastapi.responses import StreamingResponse
    return StreamingResponse(event_generator(), media_type="text/event-stream")