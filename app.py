from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

app = Flask(__name__)

# MongoDB Connection
load_dotenv()
mongo_uri = os.getenv("MONGO_URI")
client = MongoClient(mongo_uri)
db = client["webhookDB"]
collection = db["events"]


# Home Route
@app.route("/")
def home():
    return render_template("index.html")


# Webhook Route
@app.route("/webhook", methods=["POST"])
def webhook():
    event_type = request.headers.get("X-GitHub-Event")
    payload = request.json

    if not payload:
        return jsonify({"error": "No payload received"}), 400

    # PUSH EVENT
    if event_type == "push":
        author = payload["pusher"]["name"]
        to_branch = payload["ref"].split("/")[-1]
        timestamp = payload["head_commit"]["timestamp"]

        dt_object = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        event_data = {
            "author": author,
            "action": "push",
            "from_branch": None,
            "to_branch": to_branch,
            "timestamp": dt_object
        }

        collection.insert_one(event_data)

    # PULL REQUEST
    elif event_type == "pull_request":
        pr_action = payload.get("action")

        # PR Opened
        if pr_action == "opened":
            author = payload["pull_request"]["user"]["login"]
            from_branch = payload["pull_request"]["head"]["ref"]
            to_branch = payload["pull_request"]["base"]["ref"]
            timestamp = payload["pull_request"]["created_at"]

            dt_object = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

            event_data = {
                "author": author,
                "action": "pull_request",
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": dt_object
            }

            collection.insert_one(event_data)

        # PR Merged 
        elif pr_action == "closed" and payload["pull_request"]["merged"] is True:
            author = payload["pull_request"]["merged_by"]["login"]
            from_branch = payload["pull_request"]["head"]["ref"]
            to_branch = payload["pull_request"]["base"]["ref"]
            timestamp = payload["pull_request"]["merged_at"]

            dt_object = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

            event_data = {
                "author": author,
                "action": "merge",
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": dt_object
            }

            collection.insert_one(event_data)

    return jsonify({"message": "Event processed"}), 200


# Timestamp Formatting
def format_timestamp(dt):
    day = dt.day

    # Add ordinal suffix
    if 10 <= day % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")

    formatted_date = dt.strftime("%B %Y - %I:%M %p UTC")
    return f"{day}{suffix} {formatted_date}"


# Events API
@app.route("/events", methods=["GET"])
def get_events():
    events = list(
        collection.find({}, {"_id": 0})
        .sort("timestamp", -1)
    )

    formatted_events = []

    for event in events:
        formatted_time = format_timestamp(event["timestamp"])

        if event["action"] == "push":
            message = (
                f'"{event["author"]}" pushed to '
                f'"{event["to_branch"]}" on {formatted_time}'
            )

        elif event["action"] == "pull_request":
            message = (
                f'"{event["author"]}" submitted a pull request from '
                f'"{event["from_branch"]}" to '
                f'"{event["to_branch"]}" on {formatted_time}'
            )

        elif event["action"] == "merge":
            message = (
                f'"{event["author"]}" merged branch '
                f'"{event["from_branch"]}" to '
                f'"{event["to_branch"]}" on {formatted_time}'
            )

        formatted_events.append({"message": message})

    return jsonify(formatted_events)


# Run app
if __name__ == "__main__":
    app.run(debug=True)