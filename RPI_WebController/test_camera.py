#!/usr/bin/env python3
"""
Camera Test Script for RPI Bot Controller
Tests camera functionality with detailed output
"""

import sys
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_picamera2():
    """Test Picamera2 functionality"""
    print("=" * 50)
    print("🎥 TESTING PICAMERA2")
    print("=" * 50)
    
    try:
        from picamera2 import Picamera2
        print("✅ Picamera2 import successful")
        
        # Get camera info
        picam2 = Picamera2()
        camera_info = picam2.global_camera_info()
        print(f"📷 Available cameras: {camera_info}")
        
        if not camera_info:
            print("❌ No cameras detected")
            return False
        
        # Test different configurations
        configs = [
            {"main": {"size": (640, 480), "format": "RGB888"}, "controls": {"FrameRate": 30}},
            {"main": {"size": (320, 240), "format": "RGB888"}, "controls": {"FrameRate": 15}},
            {"main": {"size": (640, 480)}}
        ]
        
        for i, config_params in enumerate(configs):
            try:
                print(f"\n🔧 Testing config {i+1}: {config_params}")
                camera_config = picam2.create_video_configuration(**config_params)
                picam2.configure(camera_config)
                picam2.start()
                
                print("⏳ Camera starting (2 second delay)...")
                time.sleep(2)
                
                # Test capture
                frame = picam2.capture_array()
                print(f"✅ Capture successful! Frame shape: {frame.shape}")
                
                picam2.stop()
                picam2.close()
                return True
                
            except Exception as e:
                print(f"❌ Config {i+1} failed: {e}")
                try:
                    picam2.stop()
                except:
                    pass
        
        try:
            picam2.close()
        except:
            pass
        
        print("❌ All Picamera2 configurations failed")
        return False
        
    except ImportError as e:
        print(f"❌ Picamera2 not available: {e}")
        return False
    except Exception as e:
        print(f"❌ Picamera2 test failed: {e}")
        return False

def test_opencv():
    """Test OpenCV camera functionality"""
    print("\n" + "=" * 50)
    print("📹 TESTING OPENCV")
    print("=" * 50)
    
    try:
        import cv2
        print("✅ OpenCV import successful")
        
        # Test different backends
        backends = [
            (cv2.CAP_V4L2, "V4L2"),
            (cv2.CAP_GSTREAMER, "GStreamer"),
            (cv2.CAP_ANY, "Any")
        ]
        
        for backend, name in backends:
            try:
                print(f"\n🔧 Testing {name} backend...")
                cap = cv2.VideoCapture(0, backend)
                
                if not cap.isOpened():
                    print(f"❌ Cannot open camera with {name}")
                    cap.release()
                    continue
                
                print(f"✅ Camera opened with {name}")
                
                # Set properties
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_FPS, 30)
                
                # Test frame capture
                for attempt in range(3):
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        print(f"✅ Frame capture successful! Shape: {frame.shape}")
                        cap.release()
                        return True
                    else:
                        print(f"⚠️ Attempt {attempt + 1} failed")
                        time.sleep(0.5)
                
                cap.release()
                print(f"❌ {name} backend failed to capture frames")
                
            except Exception as e:
                print(f"❌ {name} backend error: {e}")
        
        print("❌ All OpenCV backends failed")
        return False
        
    except ImportError as e:
        print(f"❌ OpenCV not available: {e}")
        return False
    except Exception as e:
        print(f"❌ OpenCV test failed: {e}")
        return False

def test_libcamera():
    """Test libcamera command line tools"""
    print("\n" + "=" * 50)
    print("📸 TESTING LIBCAMERA COMMANDS")
    print("=" * 50)
    
    try:
        import subprocess
        
        # Test libcamera-hello
        print("🔧 Testing libcamera-hello...")
        result = subprocess.run(['libcamera-hello', '--list-cameras'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ libcamera-hello works")
            print(f"📷 Camera list:\n{result.stdout}")
            
            # Test still capture
            print("\n🔧 Testing libcamera-still...")
            result = subprocess.run([
                'libcamera-still', '--output', '/tmp/test_camera.jpg', 
                '--width', '640', '--height', '480', '--timeout', '2000'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                print("✅ libcamera-still works")
                import os
                if os.path.exists('/tmp/test_camera.jpg'):
                    size = os.path.getsize('/tmp/test_camera.jpg')
                    print(f"📁 Test image saved: {size} bytes")
                    os.remove('/tmp/test_camera.jpg')
                    return True
            else:
                print(f"❌ libcamera-still failed: {result.stderr}")
        else:
            print(f"❌ libcamera-hello failed: {result.stderr}")
        
        return False
        
    except subprocess.TimeoutExpired:
        print("❌ libcamera command timeout")
        return False
    except FileNotFoundError:
        print("❌ libcamera commands not found")
        return False
    except Exception as e:
        print(f"❌ libcamera test failed: {e}")
        return False

def check_system_info():
    """Check system information"""
    print("\n" + "=" * 50)
    print("🔍 SYSTEM INFORMATION")
    print("=" * 50)
    
    try:
        import subprocess
        import os
        
        # Check video devices
        print("📹 Video devices:")
        result = subprocess.run(['ls', '-la', '/dev/video*'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout)
        else:
            print("No video devices found")
        
        # Check user groups
        print("\n👤 User groups:")
        result = subprocess.run(['groups'], capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout.strip())
        
        # Check camera interface
        print("\n🔧 Camera interface status:")
        if os.path.exists('/boot/config.txt'):
            with open('/boot/config.txt', 'r') as f:
                config = f.read()
                if 'camera_auto_detect=1' in config:
                    print("✅ Camera auto-detect enabled")
                else:
                    print("⚠️ Camera auto-detect not found in config")
        
    except Exception as e:
        print(f"❌ System check failed: {e}")

def main():
    """Run all camera tests"""
    print("🤖 RPI Bot Camera Test Suite")
    print("=" * 50)
    
    check_system_info()
    
    results = {
        'picamera2': test_picamera2(),
        'opencv': test_opencv(),
        'libcamera': test_libcamera()
    }
    
    print("\n" + "=" * 50)
    print("📊 SUMMARY")
    print("=" * 50)
    
    working_methods = []
    for method, success in results.items():
        status = "✅ WORKING" if success else "❌ FAILED"
        print(f"{method.upper()}: {status}")
        if success:
            working_methods.append(method)
    
    print(f"\n🎯 Working camera methods: {working_methods}")
    
    if working_methods:
        print("✅ Camera is available! The web controller should work.")
        recommended = working_methods[0]
        print(f"💡 Recommended method: {recommended}")
    else:
        print("❌ No camera methods working. Check hardware and permissions.")
        print("\n🔧 Troubleshooting steps:")
        print("1. Enable camera: sudo raspi-config -> Interface Options -> Camera")
        print("2. Add user to video group: sudo usermod -a -G video $USER")
        print("3. Reboot system: sudo reboot")
        print("4. Check cable connections")

if __name__ == "__main__":
    main()
