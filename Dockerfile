FROM python:3.11-slim

# Install dependencies: Xvfb for virtual display, x11vnc for VNC, fluxbox for window manager,
# noVNC/websockify for browser access, AND ffmpeg for moviepy.
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb x11vnc fluxbox novnc websockify ffmpeg \
 && rm -rf /var/lib/apt/lists/*

# Install Python dependencies (pygame, moviepy, etc.)
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy your game code and assets
COPY . /app
WORKDIR /app

# Expose the port for noVNC
EXPOSE 8080

# Copy or create a script that launches everything
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

CMD ["./start.sh"]