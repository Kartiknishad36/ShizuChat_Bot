"""
Local BadAPI stub — original git repo often unavailable on Railway.
Provides minimal `.api` used by Commands/Gemini/Chatgpt/Bard modules.
"""
from __future__ import annotations


class _API:
    """Minimal stand-in for BadAPI.api"""

    async def chatgpt(self, query: str, mode: int = 1) -> str:
        return (
            "⚠️ AI backend not configured.\n"
            f"Your query: {str(query)[:200]}\n"
            "Set up a real AI API or restore BadAPI package."
        )

    async def gemini(self, query: str) -> str:
        return await self.chatgpt(query)

    async def bard(self, query: str) -> str:
        return await self.chatgpt(query)

    async def blackbox(self, query: str) -> str:
        return await self.chatgpt(query)

    def __getattr__(self, name: str):
        async def _fallback(*args, **kwargs):
            q = args[0] if args else kwargs.get("query", "")
            return await self.chatgpt(str(q))

        return _fallback


api = _API()
