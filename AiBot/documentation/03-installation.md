# AiBot - Installation & Setup Guide

## 🚀 Quick Start

### Prerequisites

- **Raspberry Pi 5** (or compatible)
- **Python 3.8+**
- **Azure AI Foundry** configured and accessible
- **Hailo AI Hat** (optional, for enhanced object detection)
- **Hardware components** (optional for simulation):
  - PCA9685 PWM Driver (I2C address 0x40)
  - Motors with motor driver board (L298N recommended)
  - SG90 servo motors (2x for camera pan-tilt)
  - External power supply for motors (6-12V)
  - Camera module (for object detection)
  - Robotic arm servos (optional)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/sgudivada_microsoft/robo_rumble.git
   cd AiBot
   ```

2. **Run the automated setup script**:
   ```bash
   sudo ./setup.sh
   ```
   
   ⚠️ **Note**: The setup script requires `sudo` privileges to:
   - Enable I2C interface using `raspi-config`
   - Install system packages (`i2c-tools`)
   - Modify system configuration files if needed
   
   The setup script will:
   - ✅ Check Python 3.8+ installation
   - ✅ Enable I2C interface for sensor communication
   - ✅ Install I2C tools for hardware debugging
   - ✅ Install Hailo NPU system packages (hailo-all, python3-hailort)
   - ✅ Create a virtual environment with system site packages access
   - ✅ Install all required dependencies from `requirements.txt`
   - ✅ Test Azure OpenAI and Hailo NPU integrations
   - ✅ Optionally install development dependencies (pytest, black, flake8, mypy)
   - ✅ Install the AiBot package in development mode
   - ✅ Create an activation script (`activate_venv.sh`)

3. **Activate the virtual environment** (after setup):
   ```bash
   source ./activate_venv.sh
   # OR
   source venv/bin/activate
   ```

4. **Set up Azure AI Foundry** (if not already configured):

   # Configure Azure AI Foundry endpoint and credentials
   # See Azure AI Foundry documentation for setup details
   az login
   
   # Set your endpoint URL and API key in environment variables
   export AZURE_AI_ENDPOINT="your_endpoint_url"
   export AZURE_AI_API_KEY="your_api_key"

### First Run

After installation, you can immediately start using AiBot:

```bash
# Activate the virtual environment
source ./activate_venv.sh

# Run AiBot in interactive mode
python main.py

# Or run in orchestrator mode
python main.py -m orchestrator
```

## Setup Script Features

The `setup.sh` script provides a robust, automated setup process with the following features:

### 🔧 **Automated Environment Management**
- **Python Compatibility Check**: Verifies Python 3.8+ is available
- **I2C Interface Setup**: Automatically enables I2C for sensor communication
- **Hailo NPU Setup**: Installs Hailo system packages for object detection
- **System Package Installation**: Installs required I2C tools and Hailo dependencies
- **Virtual Environment**: Creates isolated Python environment with system site packages access
- **Dependency Installation**: Automatically installs all required packages
- **Integration Testing**: Tests Azure AI and Hailo NPU integrations
- **Package Installation**: Installs AiBot in development mode for easy testing

### 🎨 **User-Friendly Experience**
- **Colored Output**: Clear status messages with color-coded feedback
- **Interactive Prompts**: Optional installation of development dependencies
- **Error Handling**: Graceful failure handling with helpful error messages
- **Progress Indicators**: Real-time feedback during installation process

### 🛠️ **Development Support**
- **Development Dependencies**: Optional installation of testing and code quality tools
- **Activation Script**: Creates `activate_venv.sh` for easy environment activation
- **Existing Environment Detection**: Smart handling of existing virtual environments

### 📝 **Usage Examples**
```bash
# First-time setup (requires sudo for I2C and Hailo setup)
sudo ./setup.sh

# Re-run setup (will prompt to recreate environment)
sudo ./setup.sh

# Quick environment activation anytime
source ./activate_venv.sh

# Test Hailo NPU availability
python -c "import hailo; print('Hailo NPU ready')"

# Deactivate when done
deactivate
```

## Hailo NPU Setup (Object Detection)

AiBot supports object detection using the Hailo AI Hat. The object detection plugin can identify and track 80+ object classes including:

**Common Objects**: person, car, bicycle, dog, cat, sports ball, bottle, cup, laptop, cell phone, book, chair, etc.

### Prerequisites
- **Hailo AI Hat** attached to Raspberry Pi 5
- **Camera module** connected
- **System packages** installed (hailort, python3-hailort)

### Setup Process

1. **Install Hailo system packages**:
   ```bash
   sudo apt update
   sudo apt install hailo-all python3-hailort
   ```

2. **Verify Hailo installation**:
   ```bash
   python3 -c "import hailo; print('✅ Hailo module available')"
   ```

3. **Create virtual environment with system packages**:
   ```bash
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

**Important**: The virtual environment must be created with `--system-site-packages` to access the hailort system package. The AiBot setup script does this automatically.

4. **Download Hailo models** (optional, place in `resources/models/hailo8/`):
   - yolov8m.hef (recommended)
   - yolov6n.hef (fastest)
   - yolov5m_seg.hef (with segmentation)

### Object Detection Commands

Once initialized, you can use natural language commands like:
- `"initialize object detection"` - Set up the Hailo NPU
- `"what do you see?"` - Detect all objects in view
- `"look for a person"` - Search for specific objects
- `"start tracking person"` - Begin tracking an object
- `"what are you tracking?"` - Get tracking status
- `"stop tracking"` - Stop object tracking

## Troubleshooting Installation

### Common Issues

**Python Version Issues**:
```bash
# Check Python version
python3 --version
# Should be 3.8 or higher
```

**Virtual Environment Issues**:
```bash
# Remove existing environment
rm -rf venv/
# Re-run setup with sudo (creates venv with --system-site-packages)
sudo ./setup.sh
```

**Hailo NPU Issues**:
```bash
# Check Hailo system package installation
python3 -c "import hailo; print('Hailo available')"
# If fails, reinstall system packages
sudo apt install hailo-all python3-hailort
# Ensure venv has system site packages access
python -c "import sys; print('system-site-packages' in str(sys.path))"
```

**Azure AI Foundry Connection Issues**:
```bash
# Check Azure AI Foundry connection
curl -H "Authorization: Bearer $AZURE_AI_API_KEY" $AZURE_AI_ENDPOINT/models
# Verify credentials
az account show
```

**Hardware Detection Issues**:
```bash
# Check I2C devices
sudo i2cdetect -y 1
# Should show device at 0x40 (PCA9685)
```
