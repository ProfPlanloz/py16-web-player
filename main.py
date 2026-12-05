"""Pygbag entry point, with visible Python startup errors."""
import asyncio
import platform
import traceback

async def main():
    bridge = platform.window.parent.py16Bridge
    try:
        bridge.phase('Python gestartet – initialisiere Pygame …')
        import pygame
        from py16.player import run_player
        await run_player(bridge)
    except Exception:
        message = traceback.format_exc()
        print(message)
        bridge.fatal(message)

asyncio.run(main())
