"""Local MCP transport only. No external API or credentials."""
import os
from mcp.server.fastmcp import FastMCP
from social.core import Store

mcp = FastMCP("MedInfo Social (simulation)")
store = Store(os.environ.get("SOCIAL_DB","data/social.sqlite"))

@mcp.tool()
def list_videos() -> list[dict]:
    """List local video metadata, not media contents."""
    return store.assets()

@mcp.tool()
def list_publications() -> list[dict]:
    """Read calendar; simulated status never means published."""
    return store.posts()

@mcp.tool()
def create_draft(asset_id: str, platform: str, caption: str, due_at: str) -> dict:
    """Create an unapproved draft. due_at ISO 8601 with explicit timezone. No posting."""
    return {"id":store.draft(asset_id,platform,caption,due_at),"status":"draft","mode":"simulation"}

@mcp.tool()
def cancel_draft(publication_id: str) -> dict:
    """Cancel a draft or an approved but unprocessed publication."""
    store.transition(publication_id,"cancelled")
    return {"status":"cancelled","id":publication_id}

@mcp.tool()
def list_synthetic_interactions() -> list[dict]:
    """Test inbox categories only; no real comments or personal data."""
    return store.inbox()

if __name__ == "__main__":
    mcp.run(transport="stdio")
