#!/usr/bin/env python3
"""
Camera Test Web Server
Simple Flask app to test camera streaming functionality
"""

import sys
# Add system packages path for picamera2 access
sys.path.insert(0, '/usr/lib/python3/dist-packages')

from flask import Flask, render_template, jsonify, Response
import cv2
import numpy as np
import threading
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Try to import picamera2 for RPi 5
try:
    from picamera2 import Picamera2
    PICAMERA2_AVAILABLE = True
    logger.info("picamera2 available for RPi 5")
except ImportError:
    PICAMERA2_AVAILABLE = False
    logger.warning("picamera2 not available, using cv2 fallback")

class CameraStreamer:
    """Simplified camera streaming for testing"""
    def __init__(self):
        self.camera = None
        self.camera_type = None
        self.frame_count = 0
        self.initialize_camera()
    
    def initialize_camera(self):
        """Initialize camera with robust error handling"""
        logger.info("🎥 Initializing camera...")
        
        if PICAMERA2_AVAILABLE:
            if self._initialize_picamera2():
                return
                
        logger.warning("⚠️ Camera initialization failed")
        self.camera = None
        self.camera_type = None
    
    def _initialize_picamera2(self):
        """Initialize Picamera2"""
        try:
            logger.info("📹 Trying Picamera2...")
            picam2 = Picamera2()
            
            # Simple configuration
            camera_config = picam2.create_video_configuration(
                main={"size": (640, 480), "format": "RGB888"},
                controls={"FrameRate": 30}
            )
            picam2.configure(camera_config)
            picam2.start()
            
            # Test capture
            time.sleep(2)
            test_frame = picam2.capture_array()
            
            if test_frame is not None:
                self.camera = picam2
                self.camera_type = "picamera2"
                logger.info(f"✅ Picamera2 initialized successfully")
                return True
                
        except Exception as e:
            logger.error(f"❌ Picamera2 failed: {e}")
            
        return False
    
    def get_frame(self):
        """Get frame from camera"""
        if self.camera is None:
            # Placeholder frame
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "Camera Not Available", (150, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            return frame
        
        try:
            if self.camera_type == "picamera2":
                frame = self.camera.capture_array()
                # Convert RGB to BGR for OpenCV
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                self.frame_count += 1
                return frame
                
        except Exception as e:
            logger.error(f"Frame capture error: {e}")
            
        return None
    
    def generate_frames(self):
        """Generate frames for streaming"""
        logger.info("🎬 Starting frame generation...")
        
        while True:
            try:
                frame = self.get_frame()
                if frame is not None:
                    # Encode frame as JPEG
                    ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                    
                    if ret:
                        frame_bytes = buffer.tobytes()
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                        
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Frame generation error: {e}")
                time.sleep(1)

# Initialize camera
camera_streamer = CameraStreamer()

@app.route('/')
def index():
    """Simple camera test page"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Camera Test</title>
        <style>
            body { font-family: Arial; text-align: center; padding: 20px; background: #2c3e50; color: white; }
            .camera-feed { border: 2px solid #3498db; border-radius: 10px; max-width: 90%; }
            .status { margin: 20px; padding: 10px; background: #34495e; border-radius: 5px; }
        </style>
    </head>
    <body>
        <h1>🤖 RPI Bot Camera Test</h1>
        <div class="status" id="status">Loading...</div>
        <img src="/video_feed" class="camera-feed" alt="Camera Feed">
        
        <script>
            async function checkStatus() {
                try {
                    const response = await fetch('/api/camera/status');
                    const status = await response.json();
                    document.getElementById('status').innerHTML = 
                        `Camera: ${status.available ? '✅ Working' : '❌ Not Available'} 
                         | Type: ${status.type} | Frames: ${status.frame_count}`;
                } catch (error) {
                    document.getElementById('status').innerHTML = '❌ Status Error';
                }
            }
            
            checkStatus();
            setInterval(checkStatus, 2000);
        </script>
    </body>
    </html>
    '''

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(camera_streamer.generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/camera/status')
def camera_status():
    """Camera status"""
    return jsonify({
        "available": camera_streamer.camera is not None,
        "type": camera_streamer.camera_type or "none",
        "frame_count": camera_streamer.frame_count
    })

if __name__ == '__main__':
    logger.info("🎥 Starting Camera Test Server...")
    logger.info("📱 Access at: http://<your-pi-ip>:3031")
    app.run(host='0.0.0.0', port=3031, debug=False)