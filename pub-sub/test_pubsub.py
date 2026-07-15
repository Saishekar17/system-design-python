import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from main import PubSubBroker


def test_publish_and_poll():
    broker = PubSubBroker()
    broker.create_topic("orders")
    broker.subscribe("worker-1", "orders")

    broker.publish("orders", {"order_id": 1, "item": "laptop"})
    broker.publish("orders", {"order_id": 2, "item": "phone"})

    messages = broker.poll("worker-1", "orders")
    assert len(messages) == 2
    assert messages[0].payload["order_id"] == 1


def test_acknowledge_moves_offset():
    broker = PubSubBroker()
    broker.create_topic("events")
    broker.subscribe("sub-1", "events")

    broker.publish("events", {"type": "click"})
    broker.publish("events", {"type": "scroll"})

    messages = broker.poll("sub-1", "events")
    assert len(messages) == 2

    broker.acknowledge("sub-1", "events", 1)

    messages = broker.poll("sub-1", "events")
    assert len(messages) == 1
    assert messages[0].payload["type"] == "scroll"


def test_multiple_subscribers_independent():
    broker = PubSubBroker()
    broker.create_topic("logs")
    broker.subscribe("sub-a", "logs")
    broker.subscribe("sub-b", "logs")

    broker.publish("logs", {"level": "error"})

    assert len(broker.poll("sub-a", "logs")) == 1
    assert len(broker.poll("sub-b", "logs")) == 1

    broker.acknowledge("sub-a", "logs", 1)

    assert len(broker.poll("sub-a", "logs")) == 0
    assert len(broker.poll("sub-b", "logs")) == 1


def test_lag():
    broker = PubSubBroker()
    broker.create_topic("data")
    broker.subscribe("consumer", "data")

    broker.publish("data", {"x": 1})
    broker.publish("data", {"x": 2})
    broker.publish("data", {"x": 3})

    assert broker.get_lag("consumer", "data") == 3

    broker.acknowledge("consumer", "data", 2)
    assert broker.get_lag("consumer", "data") == 1


def test_unsubscribed_poll_raises():
    broker = PubSubBroker()
    broker.create_topic("secret")

    try:
        broker.poll("random-user", "secret")
        assert False
    except Exception as e:
        assert "not subscribed" in str(e)