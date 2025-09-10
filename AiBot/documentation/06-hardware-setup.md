# AiBot - Hardware Setup Guide

## 🔧 Required Components

### Essential Hard### Power Requirements

### Power Distribution
- **Raspberry Pi**: 5V, 3A (via USB-C)
- **Servos**: 5V, 2A (4x SG90 servos for camera + arm + gripper)
- **Motors**: 6-12V, varies by motor (separate supply)
- **Logic Components**: 3.3V from Pi **Raspberry Pi 5** with GPIO access
2. **PCA9685 PWM Driver Board** (16-channel, I2C)
3. **DC Motors** (4x for mecanum wheels)
4. **Motor Driver Board** (L298N or similar)
5. **SG90 Servo Motors** (4x: 2x for camera pan-tilt, 2x for arm and gripper)
6. **MPU6050 Gyroscope/Accelerometer** (I2C sensor for orientation feedback)
7. **External Power Supply** (6-12V for motors)
8. **Jumper wires** and breadboard

### Optional Components
- **Hailo AI Hat** (for object detection)
- **Camera module** (for vision capabilities)
- **Ultrasonic sensors** (for distance measurement)
- **Additional servos** (for extended functionality)

## Wiring Diagrams

### PCA9685 PWM Driver Connection
```
Raspberry Pi    →    PCA9685
GND            →    GND
3.3V           →    VCC
GPIO 2 (SDA)   →    SDA
GPIO 3 (SCL)   →    SCL
```

### MPU6050 Gyroscope/Accelerometer Connection
```
Raspberry Pi    →    MPU6050
GND            →    GND
3.3V           →    VCC
GPIO 2 (SDA)   →    SDA
GPIO 3 (SCL)   →    SCL
```

### Motor Configuration (Default Mapping)
```
Motor Position    PCA9685 Channel    Direction Pins
Front Right       15                 IN1: 14, IN2: 13
Front Left        4                  IN1: 5,  IN2: 6
Rear Right        10                 IN1: 12, IN2: 11
Rear Left         9                  IN1: 7,  IN2: 8
```

### Camera Servo Configuration (Default)
```
Servo Function    PCA9685 Channel    Range
Camera Pan        2                  0-180° (horizontal)
Camera Tilt       3                  0-180° (vertical)
```

### Arm & Gripper Servo Configuration (Default)
```
Servo Function    PCA9685 Channel    Range        Purpose
Arm Vertical      1                  40-140°      Vertical arm movement (up/down)
Gripper           0                  20-160°      Gripper open/close control
```

### Servo Connection Details
```
SG90 Servo     →    PCA9685 & Power
Signal (Orange) →    PCA9685 Channel 0/1/2/3
VCC (Red)      →    5V Power Supply
GND (Brown)    →    Common Ground

Channel Mapping:
- Channel 0: Gripper control (open/close)
- Channel 1: Arm vertical movement (up/down)
- Channel 2: Camera pan (left/right)
- Channel 3: Camera tilt (up/down)
```

## Power Requirements

### Power Distribution
- **Raspberry Pi**: 5V, 3A (via USB-C)
- **Servos**: 5V, 1A (shared supply)
- **Motors**: 6-12V, varies by motor (separate supply)
- **Logic Components**: 3.3V from Pi

### Power Supply Recommendations
- **Motors**: 12V, 5A power supply with voltage regulator
- **Servos**: 5V, 2A dedicated supply or shared with Pi
- **Logic**: Powered from Raspberry Pi 3.3V rail

### Safety Considerations
- Use common ground for all components
- Add fuses/circuit breakers for motor power
- Ensure adequate heat dissipation for motor drivers
- Use proper gauge wire for high-current connections

## Mecanum Wheel Setup

### Wheel Orientation
```
Front View:
FL ╱╲ FR    FL = Front Left (\ pattern)
   ╱  ╲     FR = Front Right (/ pattern)
  ╱    ╲    RL = Rear Left (/ pattern)
RL ╲╱ RR    RR = Rear Right (\ pattern)
```

### Movement Patterns
```
Forward:     All wheels rotate forward
Backward:    All wheels rotate backward
Turn Left:   Left wheels backward, Right wheels forward
Turn Right:  Left wheels forward, Right wheels backward
Strafe Left: FL+RR forward, FR+RL backward
Strafe Right: FR+RL forward, FL+RR backward
```

## I2C Device Addresses

⚠️ **Note**: The AiBot setup script (`sudo ./setup.sh`) automatically enables I2C interface and installs required tools. Manual I2C configuration is typically not needed.

### Default Addresses
- **PCA9685**: 0x40 (configurable via jumpers)
- **MPU6050**: 0x68 (default) or 0x69 (AD0 high)

### Address Verification
```bash
# Check connected I2C devices
sudo i2cdetect -y 1

# Expected output should show:
# - 0x40: PCA9685 PWM driver
# - 0x68: MPU6050 gyroscope/accelerometer
```

## Hardware Validation

### Basic Connectivity Test
```bash
# Test movement system connectivity
python test_bot_movement.py

# Test camera and servo functionality
python test_camera_controller.py

```

### Individual Component Tests
```bash
# Test specific components
python test_movement_controller.py   # Motor functionality
python test_camera_controller.py     # Servo functionality
python mpu6050_data_visualizer.py    # Sensor readings
```

## Troubleshooting Hardware Issues

### Common Issues

**I2C Not Working**:
```bash
# The setup script should have enabled I2C automatically
# If still having issues, manually enable I2C interface:
sudo raspi-config
# Interface Options → I2C → Enable

# Verify I2C is enabled:
lsmod | grep i2c_bcm2835

# Check if i2c-tools is installed:
which i2cdetect
```

**Motor Not Responding**:
- Check power supply connections
- Verify motor driver wiring
- Test with multimeter for continuity

**Servo Jittering**:
- Check power supply capacity
- Verify signal wire connections
- Adjust PWM frequency in config

**Sensor Reading Errors**:
- Verify I2C address conflicts
- Check pull-up resistors on SDA/SCL
- Test with shorter wire connections

### Advanced Diagnostics
```bash
# Detailed hardware diagnostics
python -m aibot.tests.hardware_test --verbose

# Component-specific tests
python -m aibot.tests.test_pca9685
python -m aibot.tests.test_mpu6050
python -m aibot.tests.test_motors
```

## Custom Hardware Configurations

### Different Motor Drivers
- Update `MOTOR_CONFIG` in configuration
- Adjust channel mappings as needed
- Test direction pins for correct operation

### Alternative Servo Configurations
- Modify `CAMERA_SERVO_CONFIG` for different channels
- Adjust movement limits in configuration
- Calibrate servo positions for optimal range

### Additional Sensors
- Add new I2C addresses to configuration
- Create controller classes for new sensors
- Implement safety checks for sensor integration
