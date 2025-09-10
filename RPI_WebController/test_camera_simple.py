#!/usr/bin/env python3
"""
Simple camera test for debugging the streaming issue
"""

import sys
sys.path.insert(0, '/usr/lib/python3/dist-packages')

from flask import Flask, Response
import time
import io

app = Flask(__name__)

# Try to import the required libraries
try:
    from picamera2 import Picamera2
    print("✅ Picamera2 imported successfully")
    PICAMERA2_AVAILABLE = True
except ImportError as e:
    print(f"❌ Picamera2 import failed: {e}")
    PICAMERA2_AVAILABLE = False

try:
    import cv2
    print(f"✅ OpenCV imported: {cv2.__version__}")
    print(f"OpenCV attributes: {hasattr(cv2, 'putText')}, {hasattr(cv2, 'CAP_V4L2')}")
except ImportError as e:
    print(f"❌ OpenCV import failed: {e}")
    cv2 = None

try:
    import numpy as np
    print(f"✅ NumPy imported: {np.__version__}")
except ImportError as e:
    print(f"❌ NumPy import failed: {e}")
    np = None

class SimpleCameraStreamer:
    def __init__(self):
        self.camera = None
        self.initialize_camera()
    
    def initialize_camera(self):
        """Initialize camera with simple approach"""
        if PICAMERA2_AVAILABLE:
            try:
                print("🎥 Initializing Picamera2...")
                self.camera = Picamera2()
                
                # Simple config
                config = self.camera.create_video_configuration(
                    main={"size": (640, 480), "format": "RGB888"}
                )
                self.camera.configure(config)
                self.camera.start()
                
                # Wait for camera to stabilize
                time.sleep(2)
                
                print("✅ Camera initialized successfully")
                return True
                
            except Exception as e:
                print(f"❌ Camera init failed: {e}")
                self.camera = None
                return False
        
        print("❌ No camera available")
        return False
    
    def get_frame(self):
        """Get a frame from camera"""
        if self.camera is None:
            return self.create_placeholder()
        
        try:
            # Capture frame
            frame = self.camera.capture_array()
            
            if frame is not None and cv2 is not None:
                # Convert RGB to BGR for OpenCV
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                
                # Encode as JPEG
                ret, buffer = cv2.imencode('.jpg', frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 80])
                if ret:
                    return buffer.tobytes()
            
        except Exception as e:
            print(f"Frame capture error: {e}")
        
        return self.create_placeholder()
    
    def create_placeholder(self):
        """Create a simple placeholder image"""
        if np is not None and cv2 is not None:
            # Create a simple frame
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            frame[:] = (50, 50, 50)  # Gray background
            
            # Add text
            cv2.putText(frame, "Camera Test", (200, 200), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, f"Time: {time.strftime('%H:%M:%S')}", (200, 250), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 100), 2)
            
            # Encode as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                return buffer.tobytes()
        
        # Fallback: return a minimal JPEG
        return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x01\xe0\x02\x80\x03\x01"\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9'

    def generate_frames(self):
        """Generate frames for streaming"""
        while True:
            frame_bytes = self.get_frame()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(0.1)  # 10 FPS

# Initialize streamer
camera_streamer = SimpleCameraStreamer()

@app.route('/')
def index():
    return '''
    <html>
    <body>
        <h1>Simple Camera Test</h1>
        <img src="/video_feed" width="640" height="480">
        <br>
        <a href="/status">Check Status</a>
    </body>
    </html>
    '''

@app.route('/video_feed')
def video_feed():
    return Response(camera_streamer.generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():
    return f'''
    <html>
    <body>
        <h1>Camera Status</h1>
        <p>Picamera2 Available: {PICAMERA2_AVAILABLE}</p>
        <p>Camera Object: {camera_streamer.camera is not None}</p>
        <p>OpenCV Available: {cv2 is not None}</p>
        <p>NumPy Available: {np is not None}</p>
        <br>
        <a href="/">Back to Camera</a>
    </body>
    </html>
    '''

if __name__ == '__main__':
    print("🚀 Starting simple camera test server...")
    print("📱 Open: http://192.168.137.75:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)
