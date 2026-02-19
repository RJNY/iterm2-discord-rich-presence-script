"""iTerm2 Discord Rich Presence

Shows a randomized gaming-themed status on Discord while iTerm2 is in the
foreground. Clears after a configurable timeout when backgrounded. Rotates
the status message periodically to keep things fresh.

Requires: pypresence, iterm2
"""

import asyncio
import random
import signal
import time

import iterm2
from pypresence import AioPresence

from config import (
    CLIENT_ID,
    BACKGROUND_TIMEOUT_SECS,
    STATUS_ROTATE_SECS,
    STATUS_MESSAGES,
)


# ---------------------------------------------------------------------------
# Presence helpers
# ---------------------------------------------------------------------------


async def set_presence(rpc, start_time):
    """Pick a random status message and push it to Discord."""
    message = random.choice(STATUS_MESSAGES)
    await rpc.update(state=message, start=start_time)
    return message


async def clear_presence(rpc):
    """Remove the activity from Discord."""
    await rpc.clear()


def close_socket(rpc):
    """Force-close the underlying IPC socket so Discord drops the session."""
    if rpc.sock_writer:
        rpc.sock_writer.close()


# ---------------------------------------------------------------------------
# Background tasks
# ---------------------------------------------------------------------------


class PresenceState:
    """Mutable state shared between the focus monitor and background tasks."""

    def __init__(self):
        self.active = False
        self.start_time = 0.0
        self.clear_task = None
        self.rotate_task = None

    def cancel_pending_clear(self):
        if self.clear_task and not self.clear_task.done():
            self.clear_task.cancel()
            self.clear_task = None
            return True
        return False

    def has_pending_clear(self):
        return self.clear_task is not None and not self.clear_task.done()


async def delayed_clear(rpc, state):
    """Wait for the background timeout, then clear presence."""
    await asyncio.sleep(BACKGROUND_TIMEOUT_SECS)
    print("iTerm2 backgrounded: Hiding from Discord")
    await clear_presence(rpc)
    state.active = False
    state.clear_task = None


async def rotate_status(rpc, state):
    """Periodically swap the status message while presence is active."""
    while True:
        await asyncio.sleep(STATUS_ROTATE_SECS)
        if state.active:
            message = await set_presence(rpc, state.start_time)
            print(f"Rotated status: {message}")


# ---------------------------------------------------------------------------
# Signal handling
# ---------------------------------------------------------------------------


def register_cleanup(rpc):
    """Catch SIGTERM/SIGHUP/SIGINT and close the socket before exiting."""

    def handler(signum, _frame):
        try:
            print(f"Caught signal {signum}, closing RPC socket...")
            close_socket(rpc)
            print("Cleanup: Socket closed")
        except Exception as e:
            print(f"Cleanup failed: {e}")
        raise SystemExit(0)

    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, handler)


# ---------------------------------------------------------------------------
# Focus monitor
# ---------------------------------------------------------------------------


async def handle_focus_change(rpc, state, update):
    """React to an iTerm2 focus change event."""
    focus_update = update.application_active
    if focus_update is None:
        return

    if focus_update.application_active:
        if state.cancel_pending_clear():
            print("iTerm2 refocused before timeout: Keeping presence")

        if not state.active:
            state.start_time = time.time()
            message = await set_presence(rpc, state.start_time)
            state.active = True
            print(f"iTerm2 is focused: {message}")
    else:
        if state.active and not state.has_pending_clear():
            print("iTerm2 lost focus: Will hide if not refocused")
            state.clear_task = asyncio.ensure_future(
                delayed_clear(rpc, state)
            )


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------


async def main(connection):
    rpc = AioPresence(CLIENT_ID)
    try:
        await rpc.connect()
    except Exception:
        print("Discord isn't open, skipping...")
        return

    register_cleanup(rpc)

    state = PresenceState()
    state.start_time = time.time()
    state.active = True

    message = await set_presence(rpc, state.start_time)
    print(f"Script started: {message}")

    state.rotate_task = asyncio.ensure_future(rotate_status(rpc, state))

    try:
        async with iterm2.FocusMonitor(connection) as monitor:
            while True:
                update = await monitor.async_get_next_update()
                await handle_focus_change(rpc, state, update)
    finally:
        print("Script exiting, closing RPC socket...")
        if state.rotate_task:
            state.rotate_task.cancel()
        close_socket(rpc)
        print("Cleanup done")


iterm2.run_forever(main)
