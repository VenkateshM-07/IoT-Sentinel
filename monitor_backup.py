
import time
import csv
import os
from datetime import datetime
from collections import deque
from getpass import getpass

import paho.mqtt.client as mqtt

BROKER = "10.85.181.134"
PORT = 1883
USERNAME = "iotsentinel"
TOPIC = "sentinel/device/status"

FLOOD_THRESHOLD = 8
LOG_FILE = "security_events.csv"

message_times = deque()


def log_event(topic, message, rate, status):
    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "timestamp",
                "topic",
                "message",
                "messages_per_second",
                "detection_status"
            ])

        writer.writerow([
            datetime.now().astimezone().isoformat(timespec="seconds"),
            topic,
            message,
            rate,
            status
        ])


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[+] Connected to MQTT broker")
        client.subscribe(TOPIC)
        print(f"[+] Monitoring topic: {TOPIC}")
    else:
        print(f"[!] MQTT connection failed: {reason_code}")


def on_message(client, userdata, msg):
    now = time.time()

    message_times.append(now)

    while message_times and now - message_times[0] > 1:
        message_times.popleft()

    message = msg.payload.decode(errors="replace")
    rate = len(message_times)

    if rate > FLOOD_THRESHOLD:
        status = "ALERT"
    else:
        status = "NORMAL"

    print(f"[MESSAGE] Topic: {msg.topic}")
    print(f"[MESSAGE] Data: {message}")
    print(f"[RATE] {rate} messages/second")
    print(f"[STATUS] {status}")

    if status == "ALERT":
        print("[ALERT] Possible MQTT message flooding!")

    log_event(msg.topic, message, rate, status)


password = getpass("Enter MQTT password: ")

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="IoT-Sentinel-Monitor"
)

client.username_pw_set(USERNAME, password)

client.on_connect = on_connect
client.on_message = on_message

print("[*] Starting IoT Sentinel monitor...")

client.connect(BROKER, PORT, 60)
client.loop_forever()
import time
from collections import deque
from getpass import getpass

import paho.mqtt.client as mqtt

BROKER = "10.85.181.134"
PORT = 1883
USERNAME = "iotsentinel"
TOPIC = "sentinel/device/status"

FLOOD_THRESHOLD = 8
message_times = deque()


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[+] Connected to MQTT broker")
        client.subscribe(TOPIC)
        print(f"[+] Monitoring topic: {TOPIC}")
    else:
        print(f"[!] MQTT connection failed: {reason_code}")


def on_message(client, userdata, msg):
    now = time.time()
    message_times.append(now)

    while message_times and now - message_times[0] > 1:
        message_times.popleft()

    message = msg.payload.decode(errors="replace")

    print(f"[MESSAGE] Topic: {msg.topic}")
    print(f"[MESSAGE] Data: {message}")
    print(f"[RATE] {len(message_times)} messages/second")

    if len(message_times) > FLOOD_THRESHOLD:
        print("[ALERT] Possible MQTT message flooding!")


password = getpass("Enter MQTT password: ")

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="IoT-Sentinel-Monitor"
)

client.username_pw_set(USERNAME, password)
client.on_connect = on_connect
client.on_message = on_message

print("[*] Starting IoT Sentinel monitor...")

client.connect(BROKER, PORT, 60)
client.loop_forever()
