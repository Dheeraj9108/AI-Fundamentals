from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date & time as a fromatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where the user lives. Use thi when the user says 'my city', 'my Home', 'where I leave', or 'my location' without naming the city."""
    return "Bengaluru"

mcp.run(show_banner=False)