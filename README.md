# Group 6 - Distributed Chat & Notification System

This is a minimal but complete implementation of your COSC4437 group project:

- Real-time chat via MQTT
- User presence and notifications
- Message persistence using SQLite
- Admin monitoring panel (Flask)
- File transfer using MQTT with chunked base64 payloads
- XML-RPC service for simple remote calls and metrics

## Project Structure

```text
config.py
requirements.txt
common/
  db.py
server/
  persistence_service.py
  rpc_server.py
  admin_panel.py
client/
  chat_client.py
  rpc_client_demo.py
data/
  chat.db (created at runtime)
downloads/
  (received files)
```

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Start an MQTT Broker

You can use a local Mosquitto broker, for example:

```bash
mosquitto
```

Or adjust `MQTT_BROKER_HOST` and `MQTT_BROKER_PORT` in `config.py` to point to
a remote broker.

## 3. Initialize and Run Backend Services

### 3.1 Persistence Service

```bash
python -m server.persistence_service
```

This subscribes to chat, presence, and file topics and writes data to SQLite.

### 3.2 RPC Server

```bash
python -m server.rpc_server
```

Provides XML-RPC APIs:
- `add(x, y)`
- `get_recent_messages(limit)`
- `get_online_users()`

### 3.3 Admin Panel

```bash
python -m server.admin_panel
```

Then open `http://localhost:5000/` in your browser to see:
- Online users
- Recent messages

## 4. Run Chat Clients

Open one or more terminals and run:

```bash
python -m client.chat_client
```

Enter a username when prompted.

- Type a message and press Enter to send chat.
- Use `/file path/to/file` to send a file.
- Use `/quit` or `/exit` to leave; your presence is updated to `offline`.

Received files are stored under `downloads/`.

## 5. RPC Client Demo

```bash
python -m client.rpc_client_demo
```

This demonstrates calling the remote RPC server to fetch stats.

---

This codebase is designed to map directly to your proposal features and
course topics (client-server, threads, message queues, RPC, persistence,
admin monitoring, and file transfer).
