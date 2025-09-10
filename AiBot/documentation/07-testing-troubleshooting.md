# AiBot - Testing & Troubleshooting Guide

## 🧪 Testing & Validation

### Hardware Tests (Raspberry Pi 5)

AiBot includes comprehensive hardware testing scripts for the Raspberry Pi 5:

#**Azure**Azure AI Foundry Connection Issues**:
```bash
# Check Azure AI Foundry connection
curl -H "Authorization: Bearer $AZURE_AI_API_KEY" $AZURE_AI_ENDPOINT/models

# Test Azure AI Foundry service
az account showy Connection Issues**:
```bash
# Check Azure AI Foundry endpoint and credentials
echo $AZURE_AI_ENDPOINT
echo $AZURE_AI_API_KEY

# Test connection
curl -H "Authorization: Bearer $AZURE_AI_API_KEY" $AZURE_AI_ENDPOINT/healthTests
```bash
# Test basic movement functionality
python test_bot_movement.py

# Test camera and servo functionality
python test_camera_controller.py

# Test ultrasonic sensor functionality
python test_ultrasonic_sensor.py
```

#### Comprehensive Hardware Tests
```bash
# Run movement system tests
python test_bot_movement.py

# Run camera and servo tests  
python test_camera_controller.py

# Run ultrasonic sensor tests
python test_ultrasonic_sensor.py
```

#### Specialized Tests
```bash
# MPU6050 sensor testing and visualization
python mpu6050_data_visualizer.py

# Test camera and servo functionality
python test_camera_controller.py

# Test ultrasonic sensor functionality
python test_ultrasonic_sensor.py
```

### Test Features
- ⚠️  **Safety First**: All tests require user confirmation before moving hardware
- 🔧 **Real Hardware**: Tests actual PCA9685 and motor control (no mocking)
- 📊 **Comprehensive Coverage**: Tests individual motors, movement patterns, and error handling
- 🚫 **Emergency Stop**: Tests emergency stop functionality
- 📝 **Detailed Logging**: Complete test logs saved to `/tmp/movement_test.log`
- ✅ **Dependency Validation**: Ensures all required libraries are properly installed

### Test Coverage Areas

- **Hardware Tests**: GPIO and I2C validation
- **Component Tests**: Individual hardware component testing
- **Communication Tests**: WebSocket protocol testing
- **End-to-End Tests**: Complete workflow validation

## 🔧 Hardware Testing

### Available Test Scripts
```bash
# Test movement system with comprehensive diagnostics
python test_bot_movement.py

# Test camera pan-tilt and servo control
python test_camera_controller.py

# Test ultrasonic sensor functionality
python test_ultrasonic_sensor.py
```

### MPU6050 Data Visualization

The MPU6050 Data Visualizer provides real-time sensor monitoring:

```bash
# Continuous real-time visualization (20 Hz updates)
python mpu6050_data_visualizer.py

# Single reading test
python mpu6050_data_visualizer.py single

# Show help and usage
python mpu6050_data_visualizer.py help
```

**Features:**
- 📊 Real-time accelerometer data (X, Y, Z axes in g-force)
- 🌀 Real-time gyroscope data (X, Y, Z angular velocity in °/s)
- 📐 Calculated orientation angles (Roll, Pitch, Yaw in degrees)
- 🧭 Robot heading direction with compass indicators
- 🎯 Movement analysis and rotation status detection
- 📈 Visual angle representation with progress bar
- 🔍 Sensor health monitoring and error detection
- ⚙️ Automatic calibration with offset statistics

**Sample Output:**
```
🤖 MPU6050 REAL-TIME DATA VISUALIZER - AiBot Sensor Display
📊 ACCELEROMETER DATA (g-force)
   X-axis: +0.0284 g    Y-axis: -0.0074 g    Z-axis: +0.9166 g
🌀 GYROSCOPE DATA (angular velocity)  
   X-axis:  +0.000 °/s  Y-axis:  +0.000 °/s  Z-axis:  +0.000 °/s
📐 CALCULATED ORIENTATION
   Roll (X):   -0.00°   Pitch (Y):   -0.02°   Yaw (Z):    +0.00°
🤖 ROBOT ORIENTATION STATUS
   Heading: +0.00°      Direction: 🧭 N (North)    Status: ⏸️ Stationary
```

## 🔍 Troubleshooting Guide

### Common Issues & Solutions

#### Installation Issues

**Python Version Issues**:
```bash
# Check Python version
python3 --version
# Should be 3.8 or higher

# If wrong version, install correct Python
sudo apt update
sudo apt install python3.8 python3.8-venv
```

**Virtual Environment Issues**:
```bash
# Remove existing environment
rm -rf venv/
# Re-run setup with sudo
sudo ./setup.sh
```

**Dependency Issues**:
```bash
# Update pip and reinstall
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

#### Hardware Issues

**I2C Not Working**:
```bash
# Enable I2C interface
sudo raspi-config
# Interface Options → I2C → Enable

# Check I2C devices
sudo i2cdetect -y 1
# Should show 0x40 (PCA9685) and 0x68 (MPU6050)
```

**Motor Not Responding**:
- Check power supply connections
- Verify motor driver wiring
- Test with multimeter for continuity
- Check configuration in `aibot_config.py`

**Servo Jittering**:
- Check power supply capacity (need 5V, 2A+)
- Verify signal wire connections
- Adjust PWM frequency in config
- Test servo individually

**Sensor Reading Errors**:
- Verify I2C address conflicts
- Check pull-up resistors on SDA/SCL
- Test with shorter wire connections
- Run sensor diagnostic: `python mpu6050_data_visualizer.py`

#### Software Issues

**Ollama Connection Issues**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/version

# Start Ollama if needed
ollama serve

# Check model is available
ollama list
# Should show llama3.2:1b
```

**WebSocket Connection Issues**:
- Check orchestrator URL in config
- Verify network connectivity
- Check firewall settings
- Test with simple WebSocket client

**Permission Errors**:
```bash
# Add user to gpio group
sudo usermod -a -G gpio $USER

# Add user to i2c group
sudo usermod -a -G i2c $USER

# Reboot after group changes
sudo reboot
```

### Advanced Diagnostics

#### Detailed Hardware Testing
```bash
# Run comprehensive diagnostics
python -m aibot.tests.hardware_test --verbose

# Test specific components
python -m aibot.tests.test_pca9685
python -m aibot.tests.test_mpu6050
python -m aibot.tests.test_motors
```

#### Network Diagnostics
```bash
# Test WebSocket connectivity
python -m aibot.tests.test_websocket_connection

# Check network latency
ping localhost
ping orchestrator-host
```

#### Performance Monitoring
```bash
# Monitor system resources
htop

# Check CPU temperature
vcgencmd measure_temp

# Monitor I2C bus activity
sudo apt install i2c-tools
watch -n 1 'sudo i2cdetect -y 1'
```

### Debug Mode

Enable debug logging for detailed troubleshooting:

```python
# In aibot_config.py
LOG_LEVEL = "DEBUG"
```

```bash
# Run with debug output
python main.py --debug
```

### Error Codes

**Common Error Patterns:**
- `GPIO Permission Denied`: Run with sudo or add user to gpio group
- `I2C Device Not Found`: Check wiring and enable I2C
- `Azure AI Connection Timeout`: Check endpoint and API key
- `WebSocket Connection Failed`: Check orchestrator URL and network
- `Motor Movement Failed`: Check power supply and wiring

### Getting Help

**Log Collection:**
```bash
# Collect system logs
journalctl -u aibot.service --since "1 hour ago" > aibot.log

# Collect application logs
tail -n 100 /tmp/aibot.log

# Movement test report
python test_bot_movement.py > movement_test_report.txt
```

**Support Resources:**
- Check GitHub issues for known problems
- Review configuration examples
- Test with minimal hardware setup first
- Use hardware diagnostic tools before reporting issues
