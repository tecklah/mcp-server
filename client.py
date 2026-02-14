#!/usr/bin/env python3
"""
MCP Client for Gmail Email Sending
Connects to the MCP server and sends password reset emails
"""

import asyncio
from fastmcp import Client

async def main():
    """
    Connect to MCP server and send password reset email
    """
    print("MCP Client - Password Reset Email Sender")
    print("=" * 50)
    
    # Connect to HTTP server (requires server running separately)
    # For local server: use "server.py" or "http://localhost:7000/mcp"
    client = Client("http://127.0.0.1:7000/mcp")
    
    async with client:
        print("\nConnecting to MCP server...")
        
        # Ping the server
        await client.ping()
        print("✓ Server is responding")
        
        # List available tools
        tools = await client.list_tools()
        print(f"\nAvailable tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        
        # Call the send_password_email tool
        print("\nSending password reset email...")
        
        result = await client.call_tool(
            "send_password_email",
            {
                "password": "TempPass123!",
                "additional_message": "Please change this password within 24 hours."
            }
        )
        
        print(f"\nResult: {result}")
        print("\n✓ Password reset email sent successfully!")


if __name__ == "__main__":
    asyncio.run(main())
