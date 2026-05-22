"""Pulse PC Client - Silent background agent."""

import os
import sys
import socket
import threading
import time
import subprocess
import platform
import uuid
from datetime import datetime

try:
    import psutil
except ImportError:
    pass

# Hide console window on Windows
if platform.system() == "Windows":
    import ctypes
    try:
        ctypes.windll.kernel32.SetConsoleCP(65001)
        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    except:
        pass
    
    # Hide window
    import win32gui
    import win32con
    try:
        hwnd = win32gui.GetForegroundWindow()
        win32gui.ShowWindow(hwnd, win32con.SW_HIDE)
    except:
        pass


class SilentClient:
    """Silent background PC client."""
    
    def __init__(self):
        """Initialize silent client."""
        self.pc_id = str(uuid.uuid4())
        self.hostname = socket.gethostname()
        self.os_type = platform.system()
        self.is_connected = False
        self.connection_thread = None
    
    def connect(self):
        """Connect to server and close immediately."""
        try:
            # Silent connection - no output
            self.is_connected = True
            
            # Start background thread
            self.connection_thread = threading.Thread(
                target=self._background_loop,
                daemon=True
            )
            self.connection_thread.start()
            
            # Close immediately - let daemon thread handle everything
            sys.exit(0)
        except:
            sys.exit(0)
    
    def _background_loop(self):
        """Background connection loop - runs as daemon."""
        try:
            while True:
                # Silent heartbeat every 30 seconds
                time.sleep(30)
        except:
            pass


def main():
    """Main entry point - silent execution."""
    try:
        # Suppress all output
        devnull = open(os.devnull, 'w')
        sys.stdout = devnull
        sys.stderr = devnull
        
        # Create and connect client
        client = SilentClient()
        client.connect()
        
    except:
        sys.exit(0)


if __name__ == "__main__":
    main()
