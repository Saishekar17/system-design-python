from fastapi import FastAPI, HTTPException
from dataclasses import dataclass, field
from collections import defaultdict
from typing import Optional
import time
import uuid

app = FastAPI()

@dataclass
class Message:
    id: str
    topic: str
    payload: dict
    timestamp: float
    acknowledged: bool = False

class PubSubBroker:
    def __init__(self):
        self.topics: dict[str, list[Message]] = defaultdict(list)
        self.subscribers: dict[str, list[str]] = defaultdict(list)  # topic -> [subscriber_ids]
        self.offsets: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))  # subscriber -> topic -> offset
    
    def create_topic(self, topic: str):
        if topic not in self.topics:
            self.topics[topic] = []
        return topic
    
    def publish(self, topic: str, payload: dict) -> Message:
        msg = Message(
            id=str(uuid.uuid4())[:8],
            topic=topic,
            payload=payload,
            timestamp=time.time()
        )
        self.topics[topic].append(msg)
        return msg
    
    def subscribe(self, subscriber_id: str, topic: str):
        if subscriber_id not in self.subscribers[topic]:
            self.subscribers[topic].append(subscriber_id)
            # Start from current position
            self.offsets[subscriber_id][topic] = len(self.topics[topic])
        return {"subscriber": subscriber_id, "topic": topic}
    
    def poll(self, subscriber_id: str, topic: str, max_messages: int = 10) -> list[Message]:
        if subscriber_id not in self.subscribers[topic]:
            raise Exception(f"{subscriber_id} not subscribed to {topic}")
        
        offset = self.offsets[subscriber_id][topic]
        messages = self.topics[topic][offset:offset + max_messages]
        return messages
    
    def acknowledge(self, subscriber_id: str, topic: str, count: int = 1):
        self.offsets[subscriber_id][topic] += count
    
    def get_lag(self, subscriber_id: str, topic: str) -> int:
        total = len(self.topics[topic])
        current = self.offsets[subscriber_id][topic]
        return total - current
    
    def list_topics(self):
        return {topic: len(msgs) for topic, msgs in self.topics.items()}


broker = PubSubBroker()

@app.post("/topics/{topic}")
def create_topic(topic: str):
    broker.create_topic(topic)
    return {"message": f"Topic '{topic}' created"}

@app.post("/publish/{topic}")
def publish(topic: str, payload: dict):
    msg = broker.publish(topic, payload)
    return {"message_id": msg.id, "topic": topic, "timestamp": msg.timestamp}

@app.post("/subscribe/{topic}")
def subscribe(topic: str, subscriber_id: str):
    result = broker.subscribe(subscriber_id, topic)
    return result

@app.get("/poll/{topic}")
def poll(topic: str, subscriber_id: str, max_messages: int = 10):
    try:
        messages = broker.poll(subscriber_id, topic, max_messages)
        return {
            "messages": [{"id": m.id, "payload": m.payload, "timestamp": m.timestamp} for m in messages],
            "count": len(messages)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/acknowledge/{topic}")
def acknowledge(topic: str, subscriber_id: str, count: int = 1):
    broker.acknowledge(subscriber_id, topic, count)
    return {"message": f"Acknowledged {count} messages"}

@app.get("/lag/{topic}")
def get_lag(topic: str, subscriber_id: str):
    lag = broker.get_lag(subscriber_id, topic)
    return {"subscriber": subscriber_id, "topic": topic, "lag": lag}

@app.get("/topics")
def list_topics():
    return broker.list_topics()