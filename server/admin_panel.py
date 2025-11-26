from flask import Flask, render_template_string
from config import ADMIN_HOST, ADMIN_PORT
from common.db import get_recent_messages, get_online_users

app = Flask(__name__)


TEMPLATE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Group 6 - Admin Monitoring Panel</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 20px; }
      h1, h2 { color: #2c3e50; }
      table { border-collapse: collapse; width: 100%; margin-bottom: 20px; }
      th, td { border: 1px solid #ddd; padding: 8px; }
      th { background-color: #f2f2f2; }
      .status-online { color: green; font-weight: bold; }
      .status-offline { color: red; font-weight: bold; }
    </style>
  </head>
  <body>
    <h1>Distributed Chat & Notification System - Admin Panel</h1>

    <h2>Online Users</h2>
    <table>
      <tr>
        <th>Username</th>
        <th>Status</th>
        <th>Last Seen (UTC)</th>
      </tr>
      {% for u in online_users %}
      <tr>
        <td>{{ u.username }}</td>
        <td class="status-{{ u.status }}">{{ u.status }}</td>
        <td>{{ u.last_seen }}</td>
      </tr>
      {% endfor %}
      {% if not online_users %}
      <tr><td colspan="3">No online users.</td></tr>
      {% endif %}
    </table>

    <h2>Recent Messages</h2>
    <table>
      <tr>
        <th>Timestamp (UTC)</th>
        <th>Sender</th>
        <th>Content</th>
      </tr>
      {% for m in messages %}
      <tr>
        <td>{{ m.ts }}</td>
        <td>{{ m.sender }}</td>
        <td>{{ m.content }}</td>
      </tr>
      {% endfor %}
      {% if not messages %}
      <tr><td colspan="3">No messages yet.</td></tr>
      {% endif %}
    </table>

  </body>
</html>
"""


@app.route("/")
def index():
    messages = get_recent_messages(limit=100)
    online_users = get_online_users()
    return render_template_string(
        TEMPLATE,
        messages=messages,
        online_users=online_users,
    )


def main():
    print(f"[Admin] Starting admin panel on http://{ADMIN_HOST}:{ADMIN_PORT}")
    app.run(host=ADMIN_HOST, port=ADMIN_PORT, debug=False)


if __name__ == "__main__":
    main()
