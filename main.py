"""
GitHub Code Review Agent - Main Entry Point
Webhook server that listens for GitHub PR events and triggers AI review.
"""

import hmac
import hashlib
import json
import logging
from flask import Flask, request, jsonify
from agent.review_agent import ReviewAgent
from config import Config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
config = Config()
review_agent = ReviewAgent(config)


def verify_signature(payload: bytes, signature: str) -> bool:
    """Verify GitHub webhook signature (HMAC-SHA256)."""
    if not config.GITHUB_WEBHOOK_SECRET:
        logger.warning("No webhook secret configured — skipping signature check")
        return True
    expected = "sha256=" + hmac.new(
        config.GITHUB_WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature or "")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "version": "1.0.0"})


@app.route("/webhook", methods=["POST"])
def webhook():
    # Verify signature
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not verify_signature(request.data, signature):
        logger.warning("Invalid webhook signature")
        return jsonify({"error": "Invalid signature"}), 401

    event = request.headers.get("X-GitHub-Event", "")
    payload = request.get_json()

    if not payload:
        return jsonify({"error": "Empty payload"}), 400

    logger.info(f"Received GitHub event: {event}")

    # Only handle pull_request events
    if event == "pull_request":
        action = payload.get("action", "")
        if action in ("opened", "synchronize", "reopened"):
            pr = payload["pull_request"]
            repo_full_name = payload["repository"]["full_name"]
            pr_number = pr["number"]
            pr_title = pr["title"]
            base_branch = pr["base"]["ref"]
            head_sha = pr["head"]["sha"]

            logger.info(f"Processing PR #{pr_number}: '{pr_title}' in {repo_full_name}")

            try:
                review_agent.review_pull_request(
                    repo_full_name=repo_full_name,
                    pr_number=pr_number,
                    pr_title=pr_title,
                    base_branch=base_branch,
                    head_sha=head_sha,
                )
                return jsonify({"status": "review_submitted"}), 200
            except Exception as e:
                logger.error(f"Review failed: {e}", exc_info=True)
                return jsonify({"error": str(e)}), 500

    return jsonify({"status": "ignored", "event": event}), 200


if __name__ == "__main__":
    logger.info("Starting GitHub Code Review Agent server on port 8080")
    app.run(host="0.0.0.0", port=8080, debug=config.DEBUG)
