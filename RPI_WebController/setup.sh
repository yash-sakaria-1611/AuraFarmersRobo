#!/bin/bash

# Combined RPI Bot Web Controller Management Script
# This script combines functionality from setup.sh, setup_camera.sh, start_live.sh, and start_minimal.sh

set -e  # Exit on any error

# Color codes for better output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}🤖 $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to show usage
show_usage() {
    echo "RPI Bot Web Controller Management Script"
    echo ""
    echo "Usage: ./setup.sh [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  setup          - Basic setup (virtual environment and requirements)"
    echo "  setup-camera   - Complete camera integration setup"
    echo "  start-live     - Start bot controller in live mode (with camera)"
    echo "  start-minimal  - Start bot controller in minimal mode (no camera)"
    echo "  help           - Show this help message"
    echo ""
    echo "Options for start commands:"
    echo "  --host HOST    - Host to bind to (default: 0.0.0.0)"
    echo "  --port PORT    - Port to bind to (default: 3030)"
    echo ""
    echo "Examples:"
    echo "  ./setup.sh setup-camera"
    echo "  ./setup.sh start-live --port 5000"
    echo "  ./setup.sh start-minimal --host 127.0.0.1"
}

# Function for basic setup
basic_setup() {
    print_info "Setting up RPI Bot Web Controller..."
    
    # Navigate to project directory
    cd "$(dirname "$0")"
    
    # Create virtual environment with system site packages access
    if [ ! -d "venv" ]; then
        print_info "Creating virtual environment with system packages access..."
        python3 -m venv --system-site-packages venv
        print_success "Virtual environment created with system packages access"
    else
        print_info "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    print_info "Activating virtual environment..."
    source venv/bin/activate
    print_success "Virtual environment activated"
    
    # Install requirements
    print_info "Upgrading pip..."
    pip install --upgrade pip
    
    print_info "Installing requirements..."
    pip install -r requirements.txt
    print_success "Requirements installed"
    
    print_success "Basic setup complete!"
    echo ""
    print_info "Virtual environment created with --system-site-packages flag"
    print_info "This allows access to system Python packages like picamera2, RPi.GPIO, etc."
    echo ""
    print_info "To run the controller:"
    echo "1. Activate the virtual environment: source venv/bin/activate"
    echo "2. Run the app: python app.py"
    echo "3. Access the UI at: http://<RPI_IP>:3030"
    echo ""
    print_warning "Make sure your RPI and mobile device are on the same network!"
}

# Function for camera setup
camera_setup() {
    print_info "Setting up Pi Camera integration for RPI5 Bot Controller..."
    
    # Navigate to project directory
    cd "$(dirname "$0")"
    
    # Check if running on Raspberry Pi
    if ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
        print_warning "This script is designed for Raspberry Pi. Some camera features may not work on other systems."
    fi
    
    # Create/activate virtual environment with system site packages access
    if [ ! -d "venv" ]; then
        print_info "Creating virtual environment with system packages access..."
        python3 -m venv --system-site-packages venv
    fi
    
    print_info "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    print_info "Upgrading pip..."
    pip install --upgrade pip
    
    # Install requirements
    print_info "Installing Python dependencies..."
    pip install -r requirements.txt
    
    # Install Raspberry Pi specific packages
    print_info "Installing Raspberry Pi camera libraries..."
    
    # For RPi5, install picamera2 and related system packages
    if command -v apt &> /dev/null; then
        print_info "Installing system packages for camera support..."
        sudo apt update
        sudo apt install -y python3-picamera2 python3-opencv python3-numpy
        
        print_success "System packages installed"
        print_info "picamera2 and OpenCV are now available through system packages"
    else
        print_warning "apt not found. Installing only pip packages..."
        pip install picamera2
    fi
    
    # Install additional camera dependencies (only if not available through system packages)
    print_info "Installing additional Python dependencies..."
    pip install opencv-python-headless
    pip install numpy
    
    echo ""
    print_success "Camera integration setup complete!"
    print_info "Virtual environment configured with system packages access"
    print_info "System packages like picamera2, RPi.GPIO are now accessible"
    echo ""
    print_info "To start the bot controller with camera:"
    echo "   source venv/bin/activate"
    echo "   python app.py"
    echo ""
    echo "📱 Access at: http://<your-pi-ip>:3030"
    echo "🎥 Camera feed will appear in the center of the screen"
    echo "⌨️  Press 'C' key to toggle camera feed visibility"
    echo ""
    print_info "Notes:"
    echo "   - Make sure camera is enabled: sudo raspi-config -> Interface Options -> Camera"
    echo "   - Camera resolution optimized for streaming: 640x480 @ 30fps"
    echo "   - Feed is accessible at: http://<your-pi-ip>:3030/video_feed"
}

# Function to start in live mode
start_live() {
    print_info "Starting RPI Bot Controller in LIVE mode..."
    echo "📷 Camera streaming enabled"
    echo ""
    
    # Navigate to project directory
    cd "$(dirname "$0")"
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_warning "Virtual environment not found. Running setup first..."
        basic_setup
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Parse additional arguments and pass them to the app
    shift  # Remove the 'start-live' command
    python3 app.py --mode live "$@"
}

# Function to start in minimal mode
start_minimal() {
    print_info "Starting RPI Bot Controller in MINIMAL mode..."
    echo "📷 Camera streaming disabled for better performance"
    echo ""
    
    # Navigate to project directory
    cd "$(dirname "$0")"
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_warning "Virtual environment not found. Running setup first..."
        basic_setup
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Parse additional arguments and pass them to the app
    shift  # Remove the 'start-minimal' command
    python3 app.py --mode minimal "$@"
}

# Main script logic
case "${1:-help}" in
    "setup")
        basic_setup
        ;;
    "setup-camera")
        camera_setup
        ;;
    "start-live")
        start_live "$@"
        ;;
    "start-minimal")
        start_minimal "$@"
        ;;
    "help"|"-h"|"--help")
        show_usage
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_usage
        exit 1
        ;;
esac
