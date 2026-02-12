from aiokafka import AIOKafkaProducer
import json
import os

class KafkaProducer:
    def __init__(self):
        self.producer = None
        self.bootstrap_servers = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    
    async def start(self):
        self.producer = AIOKafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode()
        )
        await self.producer.start()
    
    async def stop(self):
        if self.producer:
            await self.producer.stop()
    
    async def send_match_assigned(self, match_data):
        await self.producer.send_and_wait(
            'match-assigned',
            match_data
        )
    
    async def send_transporter_location(self, location_data):
        await self.producer.send_and_wait(
            'transporter-location',
            location_data
        )