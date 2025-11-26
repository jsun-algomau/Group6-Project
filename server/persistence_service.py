import json
import threading
from datetime import datetime

import paho.mqtt.client as mqtt

from config import (
    MQTT_BROKER_HOST,
    MQTT_BROKER_PORT,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    MQTT_CHAT_TOPIC,
    MQTT_PRESENCE_TOPIC,
    MQTT_FILE_TOPIC_PREFIX,
)
from common.db import (
    init_db,
    insert_message,
    update_presence,
    insert_file_chunk,
)


def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"[Persistence] Connected to MQTT broker with code {reason_code}")
    # Subscribe to chat messages
    client.subscribe(MQTT_CHAT_TOPIC)
    # Presence (wildcard to catch all presence)
    client.subscribe(f"{MQTT_PRESENCE_TOPIC}/#")
    # File transfers
    client.subscribe(f"{MQTT_FILE_TOPIC_PREFIX}/#")


def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode("utf-8")
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        print(f"[Persistence] Skipping non-JSON message on {topic}: {payload!r}")
        return

    if topic == MQTT_CHAT_TOPIC:
        sender = data.get("sender", "unknown")
        content = data.get("content", "")
        ts = data.get("ts") or datetime.utcnow().isoformat()
        print(f"[Persistence] Chat from {sender}: {content}")
        insert_message(sender, content, ts)

    elif topic.startswith(MQTT_PRESENCE_TOPIC):
        username = data.get("username")
        status = data.get("status", "unknown")
        if username:
            print(f"[Persistence] Presence {username} -> {status}")
            update_presence(username, status)

    elif topic.startswith(MQTT_FILE_TOPIC_PREFIX):
        transfer_id = data.get("transfer_id")
        sender = data.get("sender", "unknown")
        filename = data.get("filename", "unknown")
        chunk_index = int(data.get("chunk_index", 0))
        total_chunks = int(data.get("total_chunks", 1))
        data_b64 = data.get("data_b64", "")
        ts = data.get("ts") or datetime.utcnow().isoformat()
        print(
            f"[Persistence] File chunk {chunk_index+1}/{total_chunks} for "
            f"{filename} from {sender}, transfer_id={transfer_id}"
        )
        if transfer_id:
            insert_file_chunk(
                transfer_id,
                sender,
                filename,
                chunk_index,
                total_chunks,
                data_b64,
                ts,
            )


def main():
    print("[Persistence] Initializing database...")
    init_db()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    client.on_connect = on_connect
    client.on_message = on_message

    print(
        f"[Persistence] Connecting to MQTT broker "
        f"{MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}"
    )
    client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, keepalive=60)

    client.loop_forever()


if __name__ == "__main__":
    main()
