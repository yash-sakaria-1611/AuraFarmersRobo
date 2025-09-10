# RPI Bot Web Controller - Camera Modes

The web controller now supports two modes for optimal performance:

## Modes

### 1. LIVE Mode (Default)
- Full camera streaming with live video feed
- Higher resource usage
- Best for telepresence and visual control

### 2. MINIMAL Mode  
- Camera streaming disabled
- Lower resource usage  
- Better performance for robot control only
- Shows placeholder image instead of live feed

## Starting the Application

### Command Line Options:
```bash
# Live mode (default)
python3 app.py --mode live

# Minimal mode  
python3 app.py --mode minimal

# Custom port
python3 app.py --mode minimal --port 8080
```

### Quick Start Scripts:
```bash
# Start in minimal mode
./start_minimal.sh

# Start in live mode
./start_live.sh
```

## Runtime Mode Switching

You can switch modes while the application is running using the API:

### Get Current Mode:
```bash
curl http://localhost:3030/api/camera/mode
```

### Switch to Minimal Mode:
```bash
curl -X POST -H "Content-Type: application/json" \
     -d '{"mode":"minimal"}' \
     http://localhost:3030/api/camera/mode
```

### Switch to Live Mode:
```bash
curl -X POST -H "Content-Type: application/json" \
     -d '{"mode":"live"}' \
     http://localhost:3030/api/camera/mode
```

## Camera Status

Check camera status and mode:
```bash
curl http://localhost:3030/api/camera/status
```

## Performance Benefits

**Minimal Mode:**
- Reduced CPU usage (no camera processing)
- Lower memory consumption  
- Faster response times for robot controls
- Ideal for battery-powered operation
- Better for headless operation

**Live Mode:**
- Full camera functionality
- Real-time video streaming
- Visual feedback for control
- Ideal for telepresence applications
