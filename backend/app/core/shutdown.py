"""Graceful shutdown handler for production deployments."""

import asyncio
import signal
import sys
from typing import Optional


class GracefulShutdown:
    """Handle SIGTERM/SIGINT with graceful connection draining."""

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout
        self._shutting_down = False
        self._cleanup_tasks: list[callable] = []
        self._active_connections = 0

    @property
    def is_shutting_down(self) -> bool:
        return self._shutting_down

    def register(self):
        """Register signal handlers."""
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, self._handle_signal)

    def add_cleanup(self, func: callable):
        """Register a cleanup function to run during shutdown."""
        self._cleanup_tasks.append(func)

    def connection_started(self):
        self._active_connections += 1

    def connection_finished(self):
        self._active_connections = max(0, self._active_connections - 1)

    def _handle_signal(self, signum, frame):
        if self._shutting_down:
            return

        print(f"\n🛑 Received signal {signum}. Starting graceful shutdown...")
        self._shutting_down = True

        # Run cleanup tasks
        for task in self._cleanup_tasks:
            try:
                task()
            except Exception as e:
                print(f"Cleanup error: {e}")

        # Wait for active connections to drain
        wait_time = 0
        while self._active_connections > 0 and wait_time < self.timeout:
            print(f"⏳ Waiting for {self._active_connections} connections to finish... ({wait_time:.0f}s)")
            import time
            time.sleep(1)
            wait_time += 1

        if self._active_connections > 0:
            print(f"⚠️  Force closing {self._active_connections} remaining connections")

        print("✅ Shutdown complete")
        sys.exit(0)


# Global instance
shutdown_handler = GracefulShutdown(timeout=30)
