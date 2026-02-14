# MCP Server - Gmail Email Service

## Description
This is a Model Context Protocol (MCP) server that provides email sending capabilities via Gmail. It exposes tools for sending password reset emails and other notifications through a standardized MCP interface.

## Features
- Send password reset emails via Gmail
- FastMCP framework with HTTP transport
- Secure credential management via environment variables
- Easy integration with MCP clients

## Prerequisites
- Python 3.8 or higher
- Gmail account with App Password enabled
- Google Cloud SDK (for deployment)

## Local Development

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Set the following environment variables or update them in `server.py`:

```bash
export GMAIL_ADDRESS="your-email@gmail.com"
export GMAIL_APP_PASSWORD="your-app-password"
export PORT=7000
```

### 3. Start the MCP server

```bash
python server.py
```

The server will start on `http://localhost:7000` by default.

### 4. Test with the client

In a separate terminal, run the sample client:

```bash
python client.py
```

## How to Deploy to Google Cloud

The steps below show how to build and push the MCP server Docker image to Google Cloud Artifact Registry and deploy it to Cloud Run.

### 1. Install prerequisites

You need the following tools installed locally:

- Docker
- Pack Build (`pack` CLI)
- Google Cloud SDK (`gcloud`)

Example (macOS with Homebrew) for installing gcloud:

```bash
brew install --cask google-cloud-sdk
```

Make sure you have authenticated with your Google account:

```bash
gcloud init
gcloud auth login
```

### 2. Configure Docker and grant IAM permissions

Configure Docker to use Artifact Registry in the region:

```bash
gcloud auth configure-docker asia-southeast1-docker.pkg.dev
```

Grant the account permission to push images to Artifact Registry (replace `EMAIL` with your user or service account):

```bash
gcloud projects add-iam-policy-binding service-desk-482804 \
  --member="user:EMAIL" \
  --role="roles/artifactregistry.writer"
```

### 3. Create the Artifact Registry repository

Create a Docker repository named `mcp` in Artifact Registry:

```bash
gcloud artifacts repositories create mcp \
  --repository-format=docker \
  --location=asia-southeast1 \
  --description="Docker repo for MCP server"
```

You only need to run this once per project/region.

### 4. Build the Docker image with Pack

From the workspace root, build the server image using Buildpacks:

```bash
pack build mcp-server \
  --builder=gcr.io/buildpacks/builder \
  --path mcp-server
```

This produces a local Docker image named `mcp-server`.

### 5. Tag the image for Artifact Registry

Tag the local image with the Artifact Registry repository URL:

```bash
docker tag mcp-server \
  asia-southeast1-docker.pkg.dev/service-desk-482804/mcp/mcp-server:latest
```

### 6. Push the image to Artifact Registry

Finally, push the tagged image:

```bash
docker push asia-southeast1-docker.pkg.dev/service-desk-482804/mcp/mcp-server:latest
```

### 7. Deploy to Cloud Run

Deploy the Cloud Run service with environment variables:

```bash
gcloud run deploy mcp-server \
  --image asia-southeast1-docker.pkg.dev/service-desk-482804/mcp/mcp-server:latest \
  --region asia-southeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars GMAIL_ADDRESS="your-email@gmail.com" \
  --set-env-vars GMAIL_APP_PASSWORD="your-app-password" \
  --port 7000
```

Or use an env.yaml file:

```bash
gcloud run deploy mcp-server \
  --image asia-southeast1-docker.pkg.dev/service-desk-482804/mcp/mcp-server:latest \
  --region asia-southeast1 \
  --platform managed \
  --allow-unauthenticated \
  --env-vars-file env.yaml \
  --port 7000
```

## MCP Tools Available

### send_password_email

Send a password reset or new password email to a recipient.

**Parameters:**
- `recipient_email` (str): The email address of the recipient
- `recipient_name` (str): The name of the recipient
- `password` (str): The password to send to the recipient
- `additional_message` (str, optional): Additional message to include in the email

**Returns:**
- Success or error message

## Client Usage

### Using FastMCP Client

```python
import asyncio
from fastmcp import Client

async def main():
    # Connect to the MCP server
    client = Client("http://localhost:7000")
    
    async with client:
        # List available tools
        tools = await client.list_tools()
        
        # Send password reset email
        result = await client.call_tool(
            "send_password_email",
            {
                "recipient_email": "user@example.com",
                "recipient_name": "John Doe",
                "password": "TempPass123!",
                "additional_message": "Please change this password within 24 hours."
            }
        )
        
        print(result)

asyncio.run(main())
```

## Security Notes

- Never commit Gmail credentials to version control
- Use environment variables or secret management services for credentials
- Enable 2FA on your Gmail account and use App Passwords
- Consider using OAuth2 for production deployments
- Restrict Cloud Run service to authenticated access in production

## Troubleshooting

### Gmail Authentication Issues

If you get authentication errors:
1. Ensure 2-Step Verification is enabled on your Google Account
2. Generate an App Password at https://myaccount.google.com/apppasswords
3. Use the App Password (not your regular Gmail password)

### Port Issues

If port 7000 is already in use, set a different port:

```bash
export PORT=8000
python server.py
```

### Client Connection Issues

Make sure the server is running before starting the client. Check that the URL in the client matches your server configuration.
