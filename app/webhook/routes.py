from flask import Blueprint, request, jsonify
from enum import Enum
from app.extensions import mongo

webhook = Blueprint("Webhook", __name__, url_prefix="/webhook")


class GitHubAction(Enum):
    PUSH = "PUSH"
    PULL_REQUEST = "PULL_REQUEST"
    MERGE = "MERGE"


@webhook.route("/api/events", methods=["GET"])
def get_events():
    events = list(mongo.db.github_action.find().sort("timestamp", -1))

    # Convert ObjectId to string
    for event in events:
        event["_id"] = str(event["_id"])

    return jsonify(events)


@webhook.route("/receiver", methods=["POST"])
def receiver():
    payload = request.json

    response = {
        "request_id": None,
        "author": None,
        "action": None,
        "from_branch": None,
        "to_branch": None,
        "timestamp": None,
    }

    # ---------------- PUSH EVENT ----------------
    if "commits" in payload:
        response["action"] = GitHubAction.PUSH.value

        commits = payload.get("commits", [])
        if commits:
            first_commit = commits[0]
            response["request_id"] = first_commit.get("id")  # commit hash
            response["author"] = first_commit.get("author", {}).get("name")
            response["timestamp"] = first_commit.get("timestamp")

        # refs/heads/main → main
        ref = payload.get("ref", "")
        response["to_branch"] = ref.split("/")[-1]

    # ---------------- PULL REQUEST / MERGE EVENT ----------------
    elif "pull_request" in payload:
        pr = payload["pull_request"]

        response["request_id"] = pr.get("id")  # PR ID
        response["author"] = pr.get("user", {}).get("login")
        response["from_branch"] = pr.get("head", {}).get("ref")
        response["to_branch"] = pr.get("base", {}).get("ref")

        if pr.get("merged"):
            response["action"] = GitHubAction.MERGE.value
            response["timestamp"] = pr.get("merged_at")
        else:
            response["action"] = GitHubAction.PULL_REQUEST.value
            response["timestamp"] = pr.get("created_at")
    else:
        return jsonify({"error": "Unsupported GitHub event"}), 400

    result = mongo.db.github_action.insert_one(response)
    return jsonify({"status": "success", "id": str(result.inserted_id)}), 201
