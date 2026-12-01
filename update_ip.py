#!/usr/bin/env python3
"""Publish EC2 public IPv4 to the launcher using IMDSv2 and GitHub REST."""
import base64
import datetime
import ipaddress
import json
import os
import urllib.request

REPO = "ashari0212/task-tracker-launcher"
API = f"https://api.github.com/repos/{REPO}/contents/config.json"
META = "http://169.254.169.254/latest"

def request(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.read()

def main():
    token = request(META + "/api/token", "PUT",
                    {"X-aws-ec2-metadata-token-ttl-seconds": "60"}).decode()
    ip = ipaddress.IPv4Address(request(META + "/meta-data/public-ipv4",
                            headers={"X-aws-ec2-metadata-token": token}).decode().strip())
    if not ip.is_global:
        raise RuntimeError("Expected a public IPv4 address")
    port = int(os.environ.get("APP_PORT", "30080"))
    if not 1 <= port <= 65535:
        raise ValueError("Invalid port")
    scheme = os.environ.get("APP_SCHEME", "http")
    if scheme not in ("http", "https"):
        raise ValueError("Invalid scheme")
    url = f"{scheme}://{ip}:{port}"
    headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
               "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "Content-Type": "application/json"}
    current = json.loads(request(API + "?ref=main", headers=headers))
    old = json.loads(base64.b64decode(current["content"]))
    if old.get("url") == url:
        print("Address unchanged; no commit needed.")
        return
    config = {"url": url, "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    payload = {"message": "Update launcher EC2 address",
               "content": base64.b64encode((json.dumps(config, indent=2)+"\n").encode()).decode(),
               "sha": current["sha"], "branch": "main"}
    request(API, "PUT", headers, json.dumps(payload).encode())
    print("Launcher address published.")

if __name__ == "__main__":
    main()
