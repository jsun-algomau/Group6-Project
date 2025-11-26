import threading
import json
import base64
import os
import uuid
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

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


class ChatClient:
    def __init__(self, username: str):
        self.username = username
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if MQTT_USERNAME:
            self.client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect

        # transfer_id -> { 'filename': str, 'total': int, 'chunks': dict[int, bytes] }
        self.file_buffers = {}

    # MQTT callbacks --------------------------------------------------
    def on_connect(self, client, userdata, flags, reason_code, properties=None):
        print(f"[Client] Connected with code {reason_code}")
        client.subscribe(MQTT_CHAT_TOPIC)
        client.subscribe(f"{MQTT_FILE_TOPIC_PREFIX}/#")
        # announce presence
        self.send_presence("online")

    def on_disconnect(self, client, userdata, reason_code, properties=None):
        print(f"[Client] Disconnected with code {reason_code}")

    def on_message(self, client, userdata, msg):
        topic = msg.topic
        payload = msg.payload.decode("utf-8")
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            print(f"[Client] Non-JSON message on {topic}: {payload}")
            return

        if topic == MQTT_CHAT_TOPIC:
            sender = data.get("sender", "unknown")
            content = data.get("content", "")
            ts = data.get("ts", "")
            if sender != self.username:
                print(f"\n[{ts}] {sender}: {content}")
                print("> ", end="", flush=True)

        elif topic.startswith(MQTT_FILE_TOPIC_PREFIX):
            self.handle_incoming_file_chunk(data)

    # Presence --------------------------------------------------------
    def send_presence(self, status: str):
        payload = json.dumps(
            {
                "username": self.username,
                "status": status,
                "ts": datetime.utcnow().isoformat(),
            }
        )
        # Retained presence message per user
        topic = f"{MQTT_PRESENCE_TOPIC}/{self.username}"
        self.client.publish(topic, payload=payload, retain=True)
        print(f"[Client] Presence set to {status}")

    # Chat ------------------------------------------------------------
    def send_message(self, content: str):
        payload = json.dumps(
            {
                "sender": self.username,
                "content": content,
                "ts": datetime.utcnow().isoformat(),
            }
        )
        self.client.publish(MQTT_CHAT_TOPIC, payload=payload)

    # File transfer ---------------------------------------------------
    def send_file(self, filepath: str):
        if not os.path.isfile(filepath):
            print(f"[Client] File not found: {filepath}")
            return

        filename = os.path.basename(filepath)
        transfer_id = str(uuid.uuid4())

        chunk_size = 8 * 1024
        with open(filepath, "rb") as f:
            data = f.read()
        total_size = len(data)
        total_chunks = (total_size + chunk_size - 1) // chunk_size

        print(
            f"[Client] Sending file {filename} ({total_size} bytes) "
            f"in {total_chunks} chunks. transfer_id={transfer_id}"
        )

        for i in range(total_chunks):
            start = i * chunk_size
            end = start + chunk_size
            chunk = data[start:end]
            b64 = base64.b64encode(chunk).decode("ascii")
            payload = json.dumps(
                {
                    "transfer_id": transfer_id,
                    "sender": self.username,
                    "filename": filename,
                    "chunk_index": i,
                    "total_chunks": total_chunks,
                    "data_b64": b64,
                    "ts": datetime.utcnow().isoformat(),
                }
            )
            topic = f"{MQTT_FILE_TOPIC_PREFIX}/room1/{filename}"
            self.client.publish(topic, payload=payload)
        print("[Client] File send complete.")

    def handle_incoming_file_chunk(self, data: dict):
        transfer_id = data.get("transfer_id")
        sender = data.get("sender", "unknown")
        filename = data.get("filename", "unknown")
        chunk_index = int(data.get("chunk_index", 0))
        total_chunks = int(data.get("total_chunks", 1))
        data_b64 = data.get("data_b64", "")

        if not transfer_id:
            return

        buf = self.file_buffers.setdefault(
            transfer_id,
            {
                "filename": filename,
                "sender": sender,
                "total": total_chunks,
                "chunks": {},
            },
        )
        buf["chunks"][chunk_index] = base64.b64decode(data_b64)

        received = len(buf["chunks"])
        if received < total_chunks:
            print(
                f"\n[File] Receiving {filename} from {sender} "
                f"({received}/{total_chunks})"
            )
            print("> ", end="", flush=True)
            return

        # Reassemble
        chunks = [buf["chunks"][i] for i in range(total_chunks)]
        filedata = b"".join(chunks)
        save_path = os.path.join(DOWNLOAD_DIR, filename)
        with open(save_path, "wb") as f:
            f.write(filedata)

        print(
            f"\n[File] Received complete file {filename} from {sender}. "
            f"Saved to {save_path}"
        )
        print("> ", end="", flush=True)

        # cleanup
        del self.file_buffers[transfer_id]

    # Running ---------------------------------------------------------
    def start(self):
        print(
            f"[Client] Connecting to broker {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}..."
        )
        self.client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, keepalive=60)
        thread = threading.Thread(target=self.client.loop_forever, daemon=True)
        thread.start()

        try:
            while True:
                user_input = input("> ").strip()
                if not user_input:
                    continue
                if user_input.lower() in {"/quit", "/exit"}:
                    break
                if user_input.startswith("/file "):
                    path = user_input[len("/file ") :].strip()
                    self.send_file(path)
                else:
                    self.send_message(user_input)
        except KeyboardInterrupt:
            pass
        finally:
            self.send_presence("offline")
            self.client.disconnect()
            print("[Client] Bye.")


def main():
    username = input("Enter your username: ").strip()
    if not username:
        print("Username is required.")
        return
    client = ChatClient(username=username)
    client.start()


if __name__ == "__main__":
    main()
