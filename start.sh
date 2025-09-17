#!/bin/bash

# Start a virtual framebuffer on display :0 with resolution 800x600 (adjust as needed).
Xvfb :0 -screen 0 800x600x24 &

# Start a lightweight window manager so we can show windows (even though it's virtual).
fluxbox &

# Start the VNC server so we can connect to the virtual display. 
# '-display :0' means it connects to Xvfb; '-forever' keeps it open; '-nopw' means no password.
x11vnc -display :0 -forever -nopw -rfbport 5900 &

# Start websockify/noVNC on port 8080, forwarding to the VNC server on port 5900.
websockify --web /usr/share/novnc/ 8080 localhost:5900 &

# Now run your game. Make sure your Pygame code uses display :0
export DISPLAY=:0
python game.py