# RPI Bot Web Controller - Combined Script

## Overview
All shell scripts in the RPI_WebController directory have been combined into a single, comprehensive management script: `setup.sh`

## Original Scripts Combined
- `setup.sh` - Basic setup functionality
- `setup_camera.sh` - Camera integration setup
- `start_live.sh` - Live mode startup
- `start_minimal.sh` - Minimal mode startup

## Usage

### Basic Commands

```bash
# Show help and available commands
./setup.sh help

# Basic setup (virtual environment and requirements)
./setup.sh setup

# Complete camera integration setup
./setup.sh setup-camera

# Start in live mode (with camera streaming)
./setup.sh start-live

# Start in minimal mode (no camera streaming)
./setup.sh start-minimal
```

### Advanced Usage with Options

```bash
# Start live mode on specific port
./setup.sh start-live --port 5000

# Start minimal mode on localhost only
./setup.sh start-minimal --host 127.0.0.1

# Start with custom host and port
./setup.sh start-live --host 192.168.1.100 --port 8080
```

## Features

### Enhanced Functionality
- **Colored output** for better readability
- **Error handling** with proper exit codes
- **Automatic virtual environment detection** and creation
- **Argument parsing** for custom host/port settings
- **Comprehensive help system**

### Safety Features
- **Error checking** - script exits on any error
- **Virtual environment validation** - automatically creates if missing
- **Raspberry Pi detection** - warns if not running on RPi
- **Backup creation** - original scripts preserved in `backup_scripts/`

## Backup
Original individual scripts have been backed up to the `backup_scripts/` directory and can be restored if needed.

## Migration
You can now use the single `setup.sh` instead of the individual scripts:

| Old Command | New Command |
|-------------|-------------|
| `./setup.sh` | `./setup.sh setup` |
| `./setup_camera.sh` | `./setup.sh setup-camera` |
| `./start_live.sh` | `./setup.sh start-live` |
| `./start_minimal.sh` | `./setup.sh start-minimal` |

## Benefits
1. **Single point of management** - one script for all operations
2. **Consistent interface** - unified command structure
3. **Better error handling** - improved reliability
4. **Enhanced documentation** - built-in help system
5. **Easier maintenance** - single file to update
