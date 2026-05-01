"""
CLI tool — manually trigger a review for any public/private PR.

Usage:
    python review_cli.py --repo owner/repo --pr 42
"""

import argparse
import logging
import sys

from agent.review_agent import ReviewAgent
from config import Config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Trigger an AI code review for a GitHub PR")
    parser.add_argument("--repo", required=True, help="Repository in owner/repo format")
    parser.add_argument("--pr", required=True, type=int, help="Pull request number")
    parser.add_argument("--title", default="Manual review via CLI", help="Optional PR title override")
    parser.add_argument("--base", default="main", help="Base branch name")
    args = parser.parse_args()

    config = Config()
    try:
        config.validate()
    except EnvironmentError as e:
        logger.error(str(e))
        sys.exit(1)

    agent = ReviewAgent(config)

    # Fetch head SHA from GitHub
    import requests
    resp = requests.get(
        f"https://api.github.com/repos/{args.repo}/pulls/{args.pr}",
        headers={
            "Authorization": f"Bearer {config.GITHUB_TOKEN}",
            "Accept": "application/vnd.github+json",
        },
    )
    if not resp.ok:
        logger.error(f"Could not fetch PR info: {resp.status_code} {resp.text[:200]}")
        sys.exit(1)

    pr_data = resp.json()
    head_sha = pr_data["head"]["sha"]
    pr_title = pr_data.get("title", args.title)
    base_branch = pr_data["base"]["ref"]

    logger.info(f"Reviewing {args.repo}#{args.pr}: '{pr_title}'")
    agent.review_pull_request(
        repo_full_name=args.repo,
        pr_number=args.pr,
        pr_title=pr_title,
        base_branch=base_branch,
        head_sha=head_sha,
    )
    logger.info("Done! Check the PR for the review comment.")


if __name__ == "__main__":
    main()
