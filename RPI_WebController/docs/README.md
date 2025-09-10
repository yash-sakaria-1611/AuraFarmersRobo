# RPI Bot Web Controller

A responsive web-based controller for your 4-wheel RPI bot with live camera streaming and advanced arm controls.

## Features

### 🚗 Movement Controls
- **8-directional movement**: Forward, backward, strafe left/right, and all diagonal directions
- **Speed control**: Adjustable speed from 10% to 100%
- **Keyboard support**: WASD or arrow keys for movement, spacebar to stop

### 📹 Camera Controls & Streaming
- **Live video streaming**: Real-time camera feed with multiple backend support
- **Camera modes**: Live streaming or minimal mode for better performance
- **Camera tilt/pan**: Servo control (0-180°) with smooth positioning
- **Multi-camera support**: Picamera2 (RPi 5), OpenCV, GStreamer backends

### 🦾 Advanced Arm & Gripper Controls
- **Precise positioning**: Servo control with degree feedback (0-180°)
- **Smooth movements**: Configurable speed and acceleration
- **Predefined sequences**: Grab, drop, and wave gestures
- **Safety limits**: Movement boundaries and position tracking
- **Direct commands**: Open/close gripper, up/down arm positions

### 🚨 Safety & Performance Features
- **Emergency stop**: Immediate halt of all systems
- **Anti-glitch control**: Servo deadband and timing protection  
- **Connection monitoring**: Real-time status indicators
- **Performance modes**: Toggle camera streaming for resource optimization

## Setup Instructions

### On Your RPI:

1. **Clone/copy the files** to your RPI:
   ```bash
   # Copy the RPI_WebController folder to your RPI
   ```

2. **Run the setup script**:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Start the controller**:
   ```bash
   source venv/bin/activate
   
   # Live mode (default) - with camera streaming
   python app.py
   
   # Minimal mode - no camera for better performance  
   python app.py --mode minimal
   
   # Custom host/port
   python app.py --host 0.0.0.0 --port 8080
   ```

4. **Find your RPI's IP address**:
   ```bash
   hostname -I
   ```

### On Your Mobile Device:

1. **Connect to the same WiFi network** as your RPI
2. **Open a web browser** and navigate to: `http://<RPI_IP>:3030`
3. **Start controlling your bot!**

## File Structure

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
│   ├── index.html                   # Main web interface
│   ├── index-joy.html               # Joystick control variant
│   └── index-joystick.html          # Alternative joystick UI
├── requirements.txt                 # Python dependencies
├── setup.sh                         # Linux/macOS setup script
├── setup.ps1                        # Windows PowerShell setup
└── docs/                            # Extended documentation
    ├── README.md                    # This file
    ├── README_CAMERA.md             # Camera streaming guide
    └── CAMERA_MODES.md              # Performance modes guide
```

## API Endpoints

### Basic Control
- `GET /api/status` - Get current bot status
- `POST /api/wheels/move` - Move wheels in specified direction  
- `POST /api/wheels/stop` - Stop wheel movement
- `POST /api/emergency_stop` - Emergency stop all systems

### Camera Control
- `POST /api/camera/tilt` - Control camera tilt servo
- `POST /api/camera/pan` - Control camera pan servo  
- `GET /video_feed` - Live video stream endpoint
- `GET /api/camera/status` - Detailed camera status and diagnostics
- `POST /api/camera/reinitialize` - Manual camera reinitialization
- `GET/POST /api/camera/mode` - Get/set camera mode (live/minimal)

### Arm & Gripper Control
- `POST /api/arm/move` - Control arm position (angle)
- `POST /api/arm/up` - Move arm to up position
- `POST /api/arm/down` - Move arm to down position  
- `POST /api/gripper/move` - Control gripper position (angle)
- `POST /api/gripper/open` - Open the gripper
- `POST /api/gripper/close` - Close the gripper

### Advanced Sequences
- `POST /api/arm/grab` - Perform grab sequence
- `POST /api/arm/drop` - Perform drop sequence
- `POST /api/arm/wave` - Perform wave gesture
- `GET /api/arm_gripper/status` - Advanced controller status
- `POST /api/arm_gripper/test` - Test all arm/gripper functions

### Configuration  
- `GET/POST /api/servo/config` - Servo timing and deadband settings

## Hardware Integration

### Required Hardware
- Raspberry Pi 4/5 with camera module or USB camera
- PCA9685 16-channel PWM driver (I2C address 0x40)  
- 4x DC motors for movement
- 4x SG90 servos (arm, gripper, camera pan/tilt)

### Configuration
The controller auto-configures hardware based on these mappings:
- **Motors**: Channels 4,9,10,15 with direction pins
- **Servos**: Channels 12-15 for arm, gripper, camera pan/tilt
- **PWM Settings**: 50Hz frequency, 500-2500μs pulse width
- **Safety Limits**: Configurable movement boundaries

To integrate with your hardware, the current implementation includes placeholder methods that you can extend with your specific motor drivers and sensor integrations.

## Keyboard Controls

- **W/↑**: Move forward
- **S/↓**: Move backward  
- **A/←**: Strafe left
- **D/→**: Strafe right
- **Space**: Stop movement
- **C**: Toggle camera feed visibility
- **Escape**: Emergency stop

## Performance Modes

### Live Mode (Default)
- Full camera streaming with real-time video feed
- Best for telepresence and visual robot control
- Higher CPU/memory usage

### Minimal Mode  
- Camera streaming disabled for better performance
- Ideal for battery operation or resource-constrained scenarios
- Faster response times for robot controls

Switch modes at startup with `--mode minimal` or via API calls.

## Mobile-Friendly Design

The interface is fully responsive and optimized for mobile devices with:
- Touch-friendly buttons and sliders
- Large emergency stop button
- Clear visual feedback
- Smooth animations and transitions

## Troubleshooting

### Common Issues
1. **Can't access from mobile**: Ensure both devices are on the same network
2. **Connection issues**: Check firewall settings on RPI  
3. **Camera not working**: Try `--mode minimal` or reinitialize via `/api/camera/reinitialize`
4. **Performance issues**: Use minimal mode with `--mode minimal`
5. **Servo jitter**: Adjust deadband settings via `/api/servo/config`
6. **Hardware not responding**: Check I2C connections and PCA9685 address

### Testing & Diagnostics
- Use `/api/arm_gripper/test` to validate all hardware functions
- Check `/api/camera/status` for camera diagnostics  
- Monitor `/api/status` for system health
- Test individual components via specific API endpoints

### Additional Documentation
- See `docs/README_CAMERA.md` for detailed camera setup
- See `docs/CAMERA_MODES.md` for performance optimization  
- See `docs/COMBINED_SCRIPTS.md` for advanced usage

## Security Note

This controller runs without authentication for simplicity. For production use, consider adding:
- User authentication
- HTTPS encryption
- Access control lists
- Rate limiting

## License

Open source - feel free to modify and improve!
