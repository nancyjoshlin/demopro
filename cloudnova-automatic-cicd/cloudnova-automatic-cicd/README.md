# CloudNova — Automated GitHub Actions + Docker Hub + AWS EC2

This is a complete **application source project and CI/CD workflow** for a beginner DevOps demonstration.

## What happens when you push code?

1. You push code to the GitHub `main` branch.
2. GitHub Actions starts a hosted Ubuntu runner.
3. The runner builds a Docker image from this repository's Dockerfile.
4. GitHub Actions pushes two image tags to Docker Hub: `latest` and the commit SHA.
5. A deployment job connects to your pre-configured AWS EC2 instance over SSH.
6. EC2 pulls the commit-specific image, replaces the old container and starts the new one.
7. Open `http://EC2_PUBLIC_IP:5000` to view the website.

**Important:** The pipeline automates application build, image push and deployment after setup. It does not create your AWS account, EC2 instance, key pair, security group or Docker installation. Those are one-time prerequisites.

## Project structure

```text
cloudnova-automatic-cicd/
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── .github/
    └── workflows/
        └── deploy.yml
```

## A. Test the application locally (optional)

Install Python 3.12+ and run these commands in the project folder:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\\Scripts\\Activate.ps1
```

Ubuntu / WSL:
```bash
source .venv/bin/activate
```

Then:
```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`. The `/health` endpoint should return `{"status":"healthy"}`.

## B. Prepare Docker Hub

1. Create/sign in to a Docker Hub account.
2. Create a repository named `cloudnova-app`.
3. For this training setup, make the repository **Public** so EC2 can pull the image without a Docker Hub login.
4. Create a Docker Hub access token. Use the token in GitHub Actions; do not use your Docker Hub password.

## C. Prepare AWS EC2 once

1. Launch an Ubuntu EC2 instance.
2. Create/download its SSH key pair (`.pem`) and keep the private key safe.
3. In the EC2 security group, allow:
   - TCP 22 (SSH) only from your trainer/admin public IP.
   - TCP 5000 for the demo, preferably only from your own public IP. Avoid opening it to everyone for real workloads.
4. Connect to the instance using SSH.
5. Install and start Docker:

```bash
sudo apt update
sudo apt install -y docker.io
sudo systemctl enable --now docker
sudo usermod -aG docker ubuntu
```

6. Disconnect and reconnect so the `ubuntu` user receives the Docker group membership.
7. Verify:

```bash
docker --version
docker ps
```

If `docker ps` gives a permission error, reconnect again. Do not continue until the SSH user can run Docker without `sudo`.

## D. Add GitHub repository secrets

Upload the **extracted project files and folders** to a GitHub repository. The `.github/workflows/deploy.yml` file must be present in that repository.

In GitHub, open:

`Repository → Settings → Secrets and variables → Actions → New repository secret`

Create these five secrets:

| Secret name | Value |
|---|---|
| `DOCKERHUB_USERNAME` | Your Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token |
| `EC2_HOST` | EC2 public IPv4 address or DNS |
| `EC2_USERNAME` | `ubuntu` for standard Ubuntu EC2 |
| `EC2_SSH_KEY` | Entire private `.pem` key content, including BEGIN/END lines |

Never paste your private key or access token into source code, README, chat, or a public repository.

## E. Push to main and watch deployment

If using Git from the project folder:

```bash
git init
git add .
git commit -m "Add CloudNova application and CI/CD pipeline"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL. If the repository already has a remote, do not add it again.

In GitHub, open the **Actions** tab. The workflow should show two jobs:
- `build-and-push`
- `deploy-to-ec2`

Both jobs must succeed. Then open:

`http://YOUR_EC2_PUBLIC_IP:5000`

## F. Verify on EC2

```bash
docker ps
docker logs cloudnova-container
curl http://localhost:5000/health
```

Expected health response:
```json
{"status":"healthy"}
```

## G. Test a new deployment

Change a heading in `templates/index.html`, commit and push to `main`:

```bash
git add .
git commit -m "Update website heading"
git push
```

GitHub Actions should build a new image and deploy it automatically. Refresh the EC2 website after the workflow succeeds.

## Troubleshooting

- **SSH job fails:** Check `EC2_HOST`, `EC2_USERNAME`, the full PEM key content, port 22 rule and that the EC2 instance is running.
- **Docker permission denied:** Reconnect to EC2 after `sudo usermod -aG docker ubuntu`; check `docker ps`.
- **Website cannot open:** Check EC2 security group TCP 5000, instance status and `docker ps`.
- **Docker Hub denied:** Check repository name, username, token and repository visibility.
- **Workflow not triggered:** Confirm the branch is named `main` and the workflow exists at `.github/workflows/deploy.yml`.

## Trainer notes and limitations

- This Flask contact form is a demonstration only. It prints submitted messages to container logs and does not save them in a database.
- This project exposes the demo site on port 5000 over HTTP. For production, use HTTPS, a reverse proxy/load balancer, a domain, proper secrets management, monitoring and a hardened deployment strategy.
- The workflow uses version-tagged third-party GitHub Actions for teaching clarity. For production, review and pin third-party actions to verified commit SHAs.
- The deployment replaces the running container after pulling the new image. It is a simple single-instance learning deployment, not zero-downtime blue/green deployment.
