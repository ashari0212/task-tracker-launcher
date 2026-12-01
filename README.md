# Task Tracker Launcher

Permanent landing page: https://ashari0212.github.io/task-tracker-launcher/

GitHub Pages reads config.json. On EC2 boot, Python reads the public IPv4 using IMDSv2 and updates config.json via GitHub REST. No extra hosting or Python packages required. This is a link, not a proxy or firewall bypass. Obtain company IT approval before use.

## 1. Enable Pages

Repository Settings → Pages → Deploy from a branch → main → / (root) → Save. Wait for deployment.

## 2. Create a fine-grained personal access token

GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens. Select only this repository, grant Contents read/write, and set an expiration. Never commit or share the token. Renew before expiry.

## 3. Install on Ubuntu EC2

Run on the instance (first-time installation):

```sh
sudo apt-get update
sudo apt-get install -y python3 git
git clone https://github.com/ashari0212/task-tracker-launcher.git /tmp/task-tracker-launcher
sudo install -d -m 755 /opt/task-tracker-launcher
sudo install -m 644 /tmp/task-tracker-launcher/update_ip.py /opt/task-tracker-launcher/update_ip.py
sudo install -m 644 /tmp/task-tracker-launcher/task-tracker.service /etc/systemd/system/task-tracker.service
sudo install -m 600 /dev/null /etc/task-tracker-launcher.env
sudoedit /etc/task-tracker-launcher.env
```

Do not rerun the environment-file creation command over an existing credential file. Enter the following locally in the editor:

```ini
GITHUB_TOKEN=YOUR_FINE_GRAINED_TOKEN
APP_PORT=30080
APP_SCHEME=http
```

Then:

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now task-tracker.service
sudo journalctl -u task-tracker.service -n 30 --no-pager
```

A successful oneshot service can show inactive (dead). Failures retry every 60 seconds. To manually publish, run sudo systemctl restart task-tracker.service.

## 4. Verify

Check config.json on main, then open the Pages URL after deployment. Stop/start EC2 and verify that the changed IP is published automatically. The timestamp indicates the last address change, not a heartbeat. When EC2 is stopped the old address remains visible; the launcher cannot confirm server availability.

## Security and troubleshooting

- Repository and published address are public. Do not publish confidential company information, internal addresses or secrets. Require application authentication and restrict inbound access to authorized networks.
- HTTP is the existing default and is unencrypted. Configure trusted HTTPS before transmitting credentials or sensitive data; HTTPS to an IP requires a certificate valid for that IP.
- Pages deployment may take several minutes. Check Actions and Pages settings if stale.
- If metadata fails, check public IPv4 and IMDS availability. For GitHub 401/403 check token expiry, permissions and outbound HTTPS. For 409 retry after competing commits.
- Ensure the application starts at boot and the approved security group permits the chosen port. Request IT allowlisting if blocked; do not disable security controls.
- Uninstall: disable the service with sudo systemctl disable --now task-tracker.service, remove its unit and environment file, reload systemd and revoke the token.
