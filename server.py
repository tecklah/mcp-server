"""
MCP Server for Gmail Email Sending
Provides tools to send password reset emails via Gmail
"""
import os
from dotenv import load_dotenv
from datetime import datetime
from fastmcp import FastMCP
from gmailsender import GmailSender

load_dotenv()

# Gmail configuration - Load from environment variables
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

# Initialize Gmail sender
gmail_sender = GmailSender(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)

# Create FastMCP server with HTTP transport
mcp = FastMCP("Gmail Email Server")

@mcp.tool()
def send_password_email(
    password: str,
    additional_message: str = ""
) -> str:
    """
    Send a password reset or new password email to a recipient.
    The email will include the password securely and instructions for the user.
    
    Args:
        password: The password to send to the recipient
        additional_message: Additional message to include in the email (optional)
    
    Returns:
        Success or error message
    """

    subject = "Password Reset - Your New Password"
    intro = "Your password has been reset successfully. Here is your new password:"
    action = "For security reasons, we recommend changing this password after logging in."
    
    # Create email body
    body = f"""

{intro}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Password: {password}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{action}
"""
    
    if additional_message:
        body += f"\n{additional_message}\n"
    
    body += f"""

If you did not request this password, please contact support immediately.

Best regards,
Support Team

---
This email was sent on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
"""
    
    recipient_email = GMAIL_ADDRESS  # For demo purposes, sending to self.
    # Send the email
    success = gmail_sender.send_email(
        to_email=recipient_email,
        subject=subject,
        body=body
    )
    
    if success:
        return f"✓ Password email sent successfully to {recipient_email}"
    else:
        return f"✗ Failed to send password email to {recipient_email}"


if __name__ == "__main__":
    # Run with streamable HTTP transport
    # Set PORT env var to override default port
    port = int(os.getenv("PORT", "7000"))
    mcp.run(transport="streamable-http", port=port)