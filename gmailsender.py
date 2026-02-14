#!/usr/bin/env python3
"""
Gmail Email Sender Module
Handles sending emails via Gmail SMTP with App Password authentication
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from typing import Optional, List


class GmailSender:
    """Class to handle sending emails via Gmail SMTP"""
    
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 587
    
    def __init__(self, email: str, app_password: str):
        """
        Initialize Gmail sender
        
        Args:
            email: Your Gmail address
            app_password: Your Gmail app password (not regular password)
        """
        self.email = email
        self.app_password = app_password
    
    def send_email(
        self,
        to_email: str | List[str],
        subject: str,
        body: str,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None,
        html: bool = False
    ) -> bool:
        """
        Send an email via Gmail
        
        Args:
            to_email: Recipient email address(es)
            subject: Email subject
            body: Email body content
            cc: CC recipients (optional)
            bcc: BCC recipients (optional)
            attachments: List of file paths to attach (optional)
            html: If True, body is treated as HTML content
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            message = MIMEMultipart()
            message['From'] = self.email
            message['To'] = ', '.join(to_email) if isinstance(to_email, list) else to_email
            message['Subject'] = subject
            
            if cc:
                message['Cc'] = ', '.join(cc)
            if bcc:
                message['Bcc'] = ', '.join(bcc)
            
            # Add body
            mime_type = 'html' if html else 'plain'
            message.attach(MIMEText(body, mime_type))
            
            # Add attachments
            if attachments:
                for file_path in attachments:
                    self._attach_file(message, file_path)
            
            # Combine all recipients
            recipients = []
            if isinstance(to_email, list):
                recipients.extend(to_email)
            else:
                recipients.append(to_email)
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)
            
            # Send email
            with smtplib.SMTP(self.SMTP_SERVER, self.SMTP_PORT) as server:
                server.starttls()  # Enable TLS encryption
                server.login(self.email, self.app_password)
                server.sendmail(self.email, recipients, message.as_string())
            
            print(f"✓ Email sent successfully to {to_email}", flush=True)
            return True
            
        except Exception as e:
            print(f"✗ Error sending email: {str(e)}", flush=True)
            return False
    
    def _attach_file(self, message: MIMEMultipart, file_path: str):
        """Attach a file to the email message"""
        if not os.path.exists(file_path):
            print(f"Warning: File not found: {file_path}", flush=True)
            return
        
        with open(file_path, 'rb') as file:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(file.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {os.path.basename(file_path)}'
        )
        message.attach(part)
