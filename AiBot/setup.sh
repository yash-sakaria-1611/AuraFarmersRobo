#!/bin/bash

# AiBot Setup Script
# This script creates a virtual environment and installs all required dependencies

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$SCRIPT_DIR"
VENV_DIR="$PROJECT_DIR/venv"

echo -e "${BLUE}=== AiBot Setup Script ===${NC}"
echo "Project directory: $PROJECT_DIR"

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3 is available
check_python() {
    print_status "Checking Python installation..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_VERSION=$(python --version 2>&1 | grep -oP '\d+\.\d+')
        if [[ $(echo "$PYTHON_VERSION >= 3.8" | bc -l) -eq 1 ]]; then
            PYTHON_CMD="python"
        else
            print_error "Python 3.8 or higher is required. Found Python $PYTHON_VERSION"
            exit 1
        fi
    else
        print_error "Python is not installed. Please install Python 3.8 or higher."
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oP '\d+\.\d+\.\d+')
    print_status "Found Python $PYTHON_VERSION"
}

# Check if pip is available
check_pip() {
    print_status "Checking pip installation..."
    
    if ! $PYTHON_CMD -m pip --version &> /dev/null; then
        print_error "pip is not available. Please install pip for Python 3."
        exit 1
    fi
    
    print_status "pip is available"
}

# Install Hailo system dependencies
install_hailo_dependencies() {
    print_status "Checking Hailo NPU dependencies..."
    
    # Check if script is running with sudo privileges
    if [ "$EUID" -ne 0 ]; then
        print_warning "Script not running with sudo privileges"
        print_warning "Hailo system packages installation will be skipped"
        print_status "To install Hailo dependencies later, run: sudo ./setup.sh"
        return 0
    fi
    
    print_status "Installing Hailo system packages..."
    
    # Update package list
    apt-get update -qq
    
    # Install Hailo runtime and Python bindings
    if apt-cache show hailo-all &> /dev/null; then
        apt-get install -y hailo-all python3-hailort
        
        if [ $? -eq 0 ]; then
            print_status "Hailo packages installed successfully"
        else
            print_warning "Failed to install Hailo packages from apt repository"
            print_status "You may need to add Hailo's repository manually"
            print_status "See: https://github.com/hailo-ai/hailo-rpi5-examples"
        fi
    else
        print_warning "Hailo packages not found in current repositories"
        print_status "Please ensure you have added Hailo's official repository"
        print_status "Instructions: https://github.com/hailo-ai/hailo-rpi5-examples"
    fi
}

# Enable I2C interface
enable_i2c() {
    print_status "Checking I2C interface status..."
    
    # Check if script is running with sudo privileges
    if [ "$EUID" -ne 0 ]; then
        print_warning "Script not running with sudo privileges"
        print_warning "I2C setup will be skipped. Run 'sudo ./setup.sh' for full hardware setup"
        print_status "You can manually enable I2C later with: sudo raspi-config"
        return 0
    fi
    
    # Check if I2C is already enabled
    if lsmod | grep -q "i2c_bcm2835"; then
        print_status "I2C interface is already enabled"
        return 0
    fi
    
    print_status "Enabling I2C interface..."
    
    # Enable I2C using raspi-config non-interactively
    if command -v raspi-config &> /dev/null; then
        raspi-config nonint do_i2c 0
        
        if [ $? -eq 0 ]; then
            print_status "I2C interface enabled successfully"
            print_warning "A reboot may be required for I2C changes to take effect"
        else
            print_error "Failed to enable I2C interface using raspi-config"
            return 1
        fi
    else
        print_warning "raspi-config not found. Attempting manual I2C configuration..."
        
        # Manually enable I2C by editing config files
        CONFIG_FILE="/boot/config.txt"
        MODULES_FILE="/etc/modules"
        
        # Enable I2C in config.txt
        if [ -f "$CONFIG_FILE" ]; then
            if ! grep -q "^dtparam=i2c_arm=on" "$CONFIG_FILE"; then
                echo "dtparam=i2c_arm=on" >> "$CONFIG_FILE"
                print_status "Added I2C configuration to $CONFIG_FILE"
            fi
        fi
        
        # Add I2C modules to /etc/modules
        if [ -f "$MODULES_FILE" ]; then
            if ! grep -q "^i2c-dev" "$MODULES_FILE"; then
                echo "i2c-dev" >> "$MODULES_FILE"
                print_status "Added i2c-dev to $MODULES_FILE"
            fi
        fi
        
        print_warning "Manual I2C configuration complete. A reboot is required."
    fi
    
    # Install I2C tools
    print_status "Installing I2C tools..."
    if command -v apt-get &> /dev/null; then
        apt-get update -qq
        apt-get install -y i2c-tools
        
        if [ $? -eq 0 ]; then
            print_status "I2C tools installed successfully"
        else
            print_warning "Failed to install I2C tools"
        fi
    else
        print_warning "apt-get not found. Please install i2c-tools manually"
    fi
}

# Create virtual environment
create_venv() {
    if [ -d "$VENV_DIR" ]; then
        print_warning "Virtual environment already exists at $VENV_DIR"
        read -p "Do you want to recreate it? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            print_status "Removing existing virtual environment..."
            rm -rf "$VENV_DIR"
        else
            print_status "Using existing virtual environment"
            return 0
        fi
    fi
    
    print_status "Creating virtual environment at $VENV_DIR..."
    # Create with --system-site-packages to access Hailo system packages
    $PYTHON_CMD -m venv "$VENV_DIR" --system-site-packages
    
    if [ $? -ne 0 ]; then
        print_error "Failed to create virtual environment"
        exit 1
    fi
    
    print_status "Virtual environment created successfully with system site packages access"
}

# Activate virtual environment
activate_venv() {
    print_status "Activating virtual environment..."
    source "$VENV_DIR/bin/activate"
    
    if [ $? -ne 0 ]; then
        print_error "Failed to activate virtual environment"
        exit 1
    fi
    
    print_status "Virtual environment activated"
}

# Upgrade pip
upgrade_pip() {
    print_status "Upgrading pip..."
    python -m pip install --upgrade pip
    
    if [ $? -ne 0 ]; then
        print_warning "Failed to upgrade pip, continuing anyway..."
    else
        print_status "pip upgraded successfully"
    fi
}

# Install requirements
install_requirements() {
    if [ ! -f "$PROJECT_DIR/requirements.txt" ]; then
        print_error "requirements.txt not found in $PROJECT_DIR"
        exit 1
    fi
    
    print_status "Installing requirements from requirements.txt..."
    python -m pip install -r "$PROJECT_DIR/requirements.txt"
    
    if [ $? -ne 0 ]; then
        print_error "Failed to install requirements"
        exit 1
    fi
    
    print_status "Requirements installed successfully"
    
    # Install Azure OpenAI dependencies (mandatory for AI provider support)
    print_status "Installing Azure OpenAI dependencies (required for AI provider support)..."
    python -m pip install azure-identity>=1.19.0
    
    if [ $? -ne 0 ]; then
        print_error "Failed to install Azure OpenAI dependencies"
        exit 1
    fi
    
    print_status "Azure OpenAI dependencies installed successfully"
    
    # Test Azure integration
    print_status "Testing Azure OpenAI integration..."
    python -c "
try:
    from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
    from azure.identity import DefaultAzureCredential
    print('✅ Azure OpenAI integration available')
except ImportError as e:
    print('❌ Azure import failed:', e)
    exit(1)
" || print_warning "Azure test failed - this might indicate missing dependencies"
}

# Test Hailo integration
test_hailo_integration() {
    print_status "Testing Hailo NPU integration..."
    
    # Test if Hailo modules are accessible
    python -c "
try:
    import hailo
    print('✅ Hailo NPU module available')
except ImportError:
    print('⚠️  Hailo NPU module not available (this is optional)')
    print('   Install with: sudo apt install hailo-all python3-hailort')
" || print_warning "Hailo test completed with warnings"
}

# Install development dependencies (optional)
install_dev_dependencies() {
    print_status "Installing development dependencies..."
    python -m pip install pytest>=7.0.0 pytest-asyncio>=0.21.0 black>=22.0.0 flake8>=4.0.0 mypy>=1.0.0
    
    if [ $? -ne 0 ]; then
        print_warning "Failed to install development dependencies, continuing anyway..."
    else
        print_status "Development dependencies installed successfully"
    fi
}

# Install the package in development mode
install_package() {
    if [ -f "$PROJECT_DIR/setup.py" ]; then
        print_status "Installing AiBot package in development mode..."
        python -m pip install -e .
        
        if [ $? -ne 0 ]; then
            print_warning "Failed to install package in development mode, continuing anyway..."
        else
            print_status "AiBot package installed in development mode"
        fi
    else
        print_warning "setup.py not found, skipping package installation"
    fi
}

# Create activation script
create_activation_script() {
    print_status "Creating activation script..."
    cat > "$PROJECT_DIR/activate_venv.sh" << 'EOF'
#!/bin/bash
# Activation script for AiBot virtual environment

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"

if [ -d "$VENV_DIR" ]; then
    echo "Activating AiBot virtual environment..."
    source "$VENV_DIR/bin/activate"
    echo "Virtual environment activated. Use 'deactivate' to exit."
else
    echo "Virtual environment not found. Please run setup.sh first."
    exit 1
fi
EOF
    
    chmod +x "$PROJECT_DIR/activate_venv.sh"
    print_status "Activation script created at $PROJECT_DIR/activate_venv.sh"
}

# Main setup process
main() {
    cd "$PROJECT_DIR"
    
    check_python
    check_pip
    enable_i2c
    install_hailo_dependencies
    create_venv
    activate_venv
    upgrade_pip
    install_requirements
    test_hailo_integration
    
    # Ask if user wants development dependencies
    read -p "Do you want to install development dependencies? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        install_dev_dependencies
    fi
    
    install_package
    create_activation_script
    
    echo
    print_status "Setup completed successfully!"
    echo
    echo -e "${BLUE}Next steps:${NC}"
    
    # Check if I2C was configured
    if [ "$EUID" -eq 0 ]; then
        echo "1. If I2C or Hailo was just configured, reboot your Raspberry Pi:"
        echo "   sudo reboot"
        echo
        echo "2. After reboot, activate the virtual environment:"
        echo "   source ./activate_venv.sh"
        echo "   OR"
        echo "   source venv/bin/activate"
        echo
        echo "3. Test I2C functionality (after reboot):"
        echo "   sudo i2cdetect -y 1"
        echo
        echo "4. Test Hailo NPU (if available):"
        echo "   python -c \"import hailo; print('Hailo NPU ready')\""
        echo
        echo "5. Configure your AI provider in config/aibot_config.py:"
    else
        echo "1. For hardware I2C and Hailo NPU support, run with sudo:"
        echo "   sudo ./setup.sh"
        echo
        echo "2. Activate the virtual environment:"
        echo "   source ./activate_venv.sh"
        echo "   OR"
        echo "   source venv/bin/activate"
        echo
        echo "3. Configure your AI provider in config/aibot_config.py:"
    fi
    
    echo "   - For Azure OpenAI: Set AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, etc."
    echo "   - For Ollama: Ensure Ollama is running with llama3.2:1b model"
    echo
    
    if [ "$EUID" -eq 0 ]; then
        echo "6. Test your configuration:"
        echo "   python test_azure_config.py"
        echo
        echo "7. Run the AiBot application:"
        echo "   python main.py"
        echo
        echo "8. To deactivate the virtual environment:"
    else
        echo "4. Test your configuration:"
        echo "   python test_azure_config.py"
        echo
        echo "5. Run the AiBot application:"
        echo "   python main.py"
        echo
        echo "6. To deactivate the virtual environment:"
    fi
    
    echo "   deactivate"
    echo
    echo -e "${GREEN}Note:${NC} Azure OpenAI dependencies are now installed by default."
    echo "You can use either Azure OpenAI or Ollama as your AI provider."
    echo
    echo -e "${GREEN}Hailo NPU Support:${NC} The virtual environment is created with --system-site-packages"
    echo "to access Hailo NPU modules. Object detection will work if Hailo is properly installed."
    echo
    print_status "Happy coding! 🤖"
}

# Run main function
main "$@"
