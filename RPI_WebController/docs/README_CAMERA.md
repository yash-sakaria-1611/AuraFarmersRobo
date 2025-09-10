# RPI Bot Controller with Live Camera Feed

A comprehensive web-based robot controller with integrated live camera streaming for Raspberry Pi 5.

## Features

### Robot Control
- 🚗 **Movement Controls**: Forward, backward, strafe, diagonal movement, and turn-in-place
- 🦾 **Advanced Arm Control**: Smooth movements, predefined sequences (grab/drop/wave)
- ✋ **Gripper Control**: Open/close with precise positioning and safety limits
- 📹 **Camera Pan/Tilt**: Remote camera positioning with servo feedback
- 🎮 **Multiple Input Methods**: Touch controls, keyboard shortcuts
- 📱 **Mobile Optimized**: Responsive design for smartphones and tablets

### Live Camera Streaming
- 🎥 **Real-time Video**: Live camera feed directly in the web interface
- 🔄 **Multi-Camera Support**: Automatic detection of Picamera2 (RPi 5) or USB cameras
- 📺 **Overlay Display**: Camera feed appears as an overlay in the center of the screen
- ⚡ **Optimized Performance**: 640x480 @ 30fps for smooth streaming
- 👁️ **Toggle Visibility**: Press 'C' key or click × to show/hide camera feed
- 🎯 **Low Latency**: Optimized for real-time robot control

## Hardware Requirements

- Raspberry Pi 5 (recommended) or Raspberry Pi 4
- Pi Camera Module 3 or compatible USB camera
- PCA9685 PWM controller
- 4 DC motors for movement
- Servo motors for arm, gripper, and camera mount
- Mobile device or computer for remote control

## Installation

### Quick Setup

1. **Clone and navigate to the project:**
   ```bash
   cd /home/test/robo_rumble/RPI_WebController
   ```

2. **Run the camera setup script:**
   ```bash
   ./setup_camera.sh
   ```

3. **Start the controller:**
   ```bash
   source venv/bin/activate
   
   # Live mode (default) - with camera streaming
   python app.py
   
   # Minimal mode - no camera for better performance  
   python app.py --mode minimal
   
   # Custom host/port
   python app.py --host 0.0.0.0 --port 8080
   ```

### Manual Setup

1. **Install system dependencies:**
   ```bash
   sudo apt update
   sudo apt install -y python3-picamera2 python3-opencv python3-numpy
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python packages:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Starting the Server

```bash
source venv/bin/activate
python app.py
```

The server will start on `http://<your-pi-ip>:3030`

### Accessing the Interface

1. **From your mobile device**: Navigate to `http://<raspberry-pi-ip>:3030`
2. **Camera feed**: Automatically loads in the center overlay
3. **Toggle camera**: Press 'C' key or click the × button

### Control Methods

#### Touch Controls (Mobile)
- **Movement Grid**: 9-button directional control with dedicated turn buttons
- **Servo Sliders**: Vertical sliders for precise angle control
- **Quick Buttons**: One-touch arm/gripper/camera controls

#### Keyboard Shortcuts (Desktop)
- **W/S**: Forward/Backward
- **A/D**: Strafe Left/Right
- **Q/E**: Turn Left/Right (in place)
- **C**: Toggle camera feed
- **Space**: Emergency stop
- **Escape**: Emergency stop all systems

### Camera Feed Features

- **Real-time streaming**: Live video with minimal latency
- **Adaptive quality**: Automatically adjusts for network conditions
- **Multiple camera support**: Picamera2 (RPi 5) or USB camera fallback
- **Status indicator**: Shows camera type and availability
- **Responsive sizing**: Adapts to screen size and orientation

## API Endpoints

### Movement Control
- `POST /api/wheels/move` - Move robot in specified direction
- `POST /api/wheels/stop` - Stop all movement
- `POST /api/emergency_stop` - Emergency stop all systems

### Basic Servo Control
- `POST /api/arm/move` - Control arm position (angle)
- `POST /api/gripper/move` - Control gripper position (angle)
- `POST /api/camera/tilt` - Control camera tilt
- `POST /api/camera/pan` - Control camera pan

### Advanced Arm & Gripper Control
- `POST /api/arm/up` - Move arm to up position
- `POST /api/arm/down` - Move arm to down position  
- `POST /api/gripper/open` - Open the gripper
- `POST /api/gripper/close` - Close the gripper
- `POST /api/arm/grab` - Perform grab sequence
- `POST /api/arm/drop` - Perform drop sequence
- `POST /api/arm/wave` - Perform wave gesture
- `GET /api/arm_gripper/status` - Advanced controller status
- `POST /api/arm_gripper/test` - Test all arm/gripper functions

### Camera & Status
- `GET /video_feed` - Live camera stream (MJPEG)
- `GET /api/camera/status` - Camera availability and diagnostics
- `POST /api/camera/reinitialize` - Manual camera reinitialization
- `GET/POST /api/camera/mode` - Get/set camera mode (live/minimal)
- `GET /api/status` - Overall robot status

### Configuration  
- `GET/POST /api/servo/config` - Servo timing and deadband settings

## Configuration

### Camera Settings
The camera is optimized for streaming with these settings:
- **Resolution**: 640x480 (balance of quality and performance)
- **Frame Rate**: 30 FPS
- **Format**: RGB888 (for Picamera2) or BGR (for OpenCV)
- **Compression**: JPEG quality 70% for web streaming

### Hardware Pin Configuration
```python
# Motor channels (PCA9685)
motors = {
    "front_right": {"channel": 4, "in1": 5, "in2": 6},
    "front_left": {"channel": 15, "in1": 13, "in2": 14},
    "rear_right": {"channel": 9, "in1": 8, "in2": 7},
    "rear_left": {"channel": 10, "in1": 11, "in2": 12},
}

# Servo channels (PCA9685)
servos = {
    "camera_tilt": 15,
    "camera_pan": 14, 
    "arm": 12,
    "gripper": 13,
}

# Advanced arm/gripper configuration with safety limits
arm_gripper_config = {
    "servo_min_pulse": 500,     # Minimum pulse width (μs)
    "servo_max_pulse": 2500,    # Maximum pulse width (μs)
    "servo_movement_limits": {
        "arm_vertical": {"min": 0, "max": 120},  # Safe movement limits
        "gripper": {"min": 0, "max": 90},        # Safe movement limits
    },
    "pca9685_frequency": 50,    # PWM frequency for servos
}
```

## Troubleshooting

### Camera Issues

1. **Camera not detected:**
   ```bash
   # Enable camera interface
   sudo raspi-config
   # Navigate to: Interface Options > Camera > Enable
   
   # Check camera detection
   libcamera-hello --list-cameras
   ```

2. **Permission errors:**
   ```bash
   # Add user to video group
   sudo usermod -a -G video $USER
   # Reboot to apply changes
   sudo reboot
   ```

3. **Picamera2 import errors:**
   ```bash
   # Install picamera2 system package
   sudo apt install python3-picamera2
   
   # Or install in virtual environment
   pip install picamera2
   ```

### Network Issues

1. **Cannot access from mobile:**
   - Ensure Pi and mobile are on same WiFi network
   - Check firewall settings: `sudo ufw allow 3030`
   - Use Pi's IP address, not localhost

2. **Slow camera feed:**
   - Check `/api/camera/mode` and switch to minimal mode if needed
   - Try `/api/camera/reinitialize` to restart camera
   - Reduce JPEG quality in camera streamer
   - Lower camera resolution if needed
   - Check network bandwidth

3. **Servo issues:**
   - Check `/api/servo/config` for timing settings
   - Use `/api/arm_gripper/test` to validate hardware
   - Verify PCA9685 I2C connections and address (0x40)

### Performance Optimization

1. **Improve streaming performance:**
   - Use wired ethernet instead of WiFi
   - Reduce camera resolution to 320x240 for lower bandwidth
   - Adjust JPEG quality in `CameraStreamer.generate_frames()`

2. **Reduce latency:**
   - Enable hardware acceleration if available
   - Use lower resolution for faster encoding
   - Minimize other network traffic

## Development

### Adding New Features

1. **Custom camera effects**: Modify `CameraStreamer.get_frame()`
2. **Additional sensors**: Add new API endpoints
3. **UI improvements**: Modify `templates/index.html`

### File Structure

```
RPI_WebController/
├── app.py                           # Main Flask application with camera streaming
├── robot_controller.py              # Combined motor and servo controller
├── motor_controller.py              # DC motor control via PCA9685
├── arm_gripper_controller.py        # Advanced arm/gripper with smooth movements
├── camera_pan_tilt_controller.py    # Camera servo positioning
├── pca9685_controller.py            # PCA9685 PWM driver interface
├── camera_test_server.py            # Standalone camera testing
├── templates/
│   ├── index.html                   # Main web interface with camera overlay
│   ├── index-joy.html               # Joystick control variant
│   └── index-joystick.html          # Alternative joystick UI
├── requirements.txt                 # Python dependencies
├── setup.sh                         # Combined setup script
└── docs/                            # Extended documentation
    ├── README.md                    # Main documentation
    ├── README_CAMERA.md             # This camera-focused guide
    └── CAMERA_MODES.md              # Performance modes guide
```

## License

MIT License - Feel free to modify and distribute.

## Contributing

1. Fork the repository
2. Create feature branch
3. Test on actual Raspberry Pi hardware
4. Submit pull request

---

🤖 **Happy robot controlling with live camera feed!** 📹
