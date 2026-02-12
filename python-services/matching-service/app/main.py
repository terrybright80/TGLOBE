from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import redis
import json
from datetime import datetime
from .models import Load, Transporter, Match
from .matching_engine import MatchingEngine
from .kafka_producer import KafkaProducer

app = FastAPI(title="LoadLink Matching Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
matching_engine = MatchingEngine()
kafka_producer = KafkaProducer()

@app.on_event("startup")
async def startup_event():
    await kafka_producer.start()
    print("Matching service started")

@app.on_event("shutdown")
async def shutdown_event():
    await kafka_producer.stop()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "matching-service"}

@app.post("/api/v1/matches/find")
async def find_matches(load: Load, limit: int = 10):
    """Find available transporters for a load"""
    try:
        matches = matching_engine.find_matches(load, limit)
        return {"load_id": load.id, "matches": matches}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/matches/assign")
async def assign_match(match: Match, background_tasks: BackgroundTasks):
    """Assign a transporter to a load"""
    # Save to Redis cache
    match_key = f"match:{match.load_id}:{match.transporter_id}"
    redis_client.setex(match_key, 3600, json.dumps(match.dict()))
    
    # Publish to Kafka for other services
    background_tasks.add_task(
        kafka_producer.send_match_assigned,
        match.dict()
    )
    
    return {"status": "assigned", "match_id": match_key}

@app.get("/api/v1/matches/load/{load_id}")
async def get_load_matches(load_id: str):
    """Get all matches for a specific load"""
    pattern = f"match:{load_id}:*"
    keys = redis_client.keys(pattern)
    matches = []
    
    for key in keys:
        match_data = redis_client.get(key)
        if match_data:
            matches.append(json.loads(match_data))
    
    return {"load_id": load_id, "matches": matches}