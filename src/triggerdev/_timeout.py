"""Timeout type re-export so users don't need to import httpx2 directly."""

from httpx2 import Timeout

__all__ = ["Timeout"]
