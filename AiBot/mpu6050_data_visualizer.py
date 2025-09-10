#!/usr/bin/env python3
"""
MPU6050 Data Visualizer for AiBot
Real-time visualization of sensor data including:
- Raw accelerometer data (X, Y, Z)
- Raw gyroscope data (X, Y, Z)
- Calculated orientation angles (Roll, Pitch, Yaw)
- Robot Z orientation (heading direction)
- Sensor status and calibration info
"""

import asyncio
import logging
import time
import sys
import os
from typing import Dict, Optional

# Add the source directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import only the MPU6050Controller directly to avoid circular imports
import importlib.util
spec = importlib.util.spec_from_file_location(
    "mpu6050_controller", 
    os.path.join(os.path.dirname(__file__), 'src', 'aibot', 'hardware', 'mpu6050_controller.py')
)
mpu6050_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mpu6050_module)
MPU6050Controller = mpu6050_module.MPU6050Controller

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MPU6050DataVisualizer:
    """Real-time MPU6050 data visualization and monitoring"""
    
    def __init__(self):
        self.mpu = MPU6050Controller(calibration_samples=100)
        self.running = False
        self.update_rate = 20  # Hz
        self.display_counter = 0
        
    async def initialize(self) -> bool:
        """Initialize the MPU6050 sensor"""
        print("🔧 Initializing MPU6050 sensor...")
        
        # Initialize the sensor
        if not await self.mpu.initialize():
            print("❌ Failed to initialize MPU6050 sensor")
            return False
            
        print("✅ MPU6050 sensor initialized successfully")
        
        # Calibrate the sensor
        print("\n🎯 Calibrating MPU6050 (keep sensor still)...")
        print("   This will take about 1-2 seconds...")
        
        if not await self.mpu.calibrate():
            print("❌ Failed to calibrate MPU6050 sensor")
            return False
            
        print("✅ MPU6050 sensor calibrated successfully")
        
        # Display calibration offsets
        print(f"\n📊 Calibration Offsets:")
        print(f"   Gyro X: {self.mpu.gyro_offset_x:.4f}°/s")
        print(f"   Gyro Y: {self.mpu.gyro_offset_y:.4f}°/s")
        print(f"   Gyro Z: {self.mpu.gyro_offset_z:.4f}°/s")
        
        return True
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def format_angle(self, angle: float) -> str:
        """Format angle with direction indicator"""
        if angle > 0:
            return f"+{angle:6.2f}°"
        else:
            return f"{angle:7.2f}°"
    
    def get_direction_indicator(self, z_angle: float) -> str:
        """Get compass direction indicator based on Z angle"""
        # Normalize angle to 0-360 for easier direction calculation
        normalized = (z_angle + 360) % 360
        
        if 337.5 <= normalized or normalized < 22.5:
            return "🧭 N  (North)"
        elif 22.5 <= normalized < 67.5:
            return "🧭 NE (Northeast)"
        elif 67.5 <= normalized < 112.5:
            return "🧭 E  (East)"
        elif 112.5 <= normalized < 157.5:
            return "🧭 SE (Southeast)"
        elif 157.5 <= normalized < 202.5:
            return "🧭 S  (South)"
        elif 202.5 <= normalized < 247.5:
            return "🧭 SW (Southwest)"
        elif 247.5 <= normalized < 292.5:
            return "🧭 W  (West)"
        elif 292.5 <= normalized < 337.5:
            return "🧭 NW (Northwest)"
        else:
            return "🧭 -- (Unknown)"
    
    def get_rotation_status(self, gyro_z: float) -> str:
        """Get rotation status indicator"""
        if abs(gyro_z) < 0.5:
            return "⏸️  Stationary"
        elif gyro_z > 0:
            return "↺  Rotating Right"
        else:
            return "↻  Rotating Left"
    
    def display_data(self, data: Dict[str, float]):
        """Display formatted sensor data"""
        self.display_counter += 1
        
        # Clear screen every 20 updates for fresh display
        if self.display_counter % 20 == 1:
            self.clear_screen()
        
        # Header
        print("=" * 80)
        print("🤖 MPU6050 REAL-TIME DATA VISUALIZER - AiBot Sensor Display")
        print("=" * 80)
        print(f"📅 Update #{self.display_counter} | Rate: {self.update_rate} Hz | Press Ctrl+C to stop")
        print()
        
        # Raw Accelerometer Data
        print("📊 ACCELEROMETER DATA (g-force)")
        print("─" * 40)
        print(f"   X-axis: {data['accel_x']:+7.4f} g")
        print(f"   Y-axis: {data['accel_y']:+7.4f} g")
        print(f"   Z-axis: {data['accel_z']:+7.4f} g")
        
        # Calculate total acceleration
        total_accel = (data['accel_x']**2 + data['accel_y']**2 + data['accel_z']**2)**0.5
        print(f"   Total:  {total_accel:7.4f} g")
        print()
        
        # Raw Gyroscope Data
        print("🌀 GYROSCOPE DATA (angular velocity)")
        print("─" * 40)
        print(f"   X-axis: {data['gyro_x']:+7.3f} °/s")
        print(f"   Y-axis: {data['gyro_y']:+7.3f} °/s")
        print(f"   Z-axis: {data['gyro_z']:+7.3f} °/s")
        print()
        
        # Calculated Orientation Angles
        print("📐 CALCULATED ORIENTATION")
        print("─" * 40)
        print(f"   Roll  (X): {self.format_angle(data['angle_x'])}")
        print(f"   Pitch (Y): {self.format_angle(data['angle_y'])}")
        print(f"   Yaw   (Z): {self.format_angle(data['angle_z'])}")
        print()
        
        # Robot Z Orientation (Heading)
        print("🤖 ROBOT ORIENTATION STATUS")
        print("─" * 40)
        z_angle = data['angle_z']
        direction = self.get_direction_indicator(z_angle)
        rotation_status = self.get_rotation_status(data['gyro_z'])
        
        print(f"   Heading: {self.format_angle(z_angle)}")
        print(f"   Direction: {direction}")
        print(f"   Status: {rotation_status}")
        print(f"   Angular Vel: {data['gyro_z']:+7.3f} °/s")
        print()
        
        # Movement Detection
        print("🎯 MOVEMENT ANALYSIS")
        print("─" * 40)
        
        # Detect significant movements
        movements = []
        if abs(data['gyro_x']) > 1.0:
            movements.append(f"Roll: {data['gyro_x']:+.1f}°/s")
        if abs(data['gyro_y']) > 1.0:
            movements.append(f"Pitch: {data['gyro_y']:+.1f}°/s")
        if abs(data['gyro_z']) > 1.0:
            movements.append(f"Yaw: {data['gyro_z']:+.1f}°/s")
        
        if movements:
            print(f"   Active: {', '.join(movements)}")
        else:
            print("   Status: 🛑 No significant movement detected")
        
        # Acceleration status
        if total_accel > 1.1:
            print(f"   Accel: ⚡ High acceleration ({total_accel:.2f}g)")
        elif total_accel < 0.9:
            print(f"   Accel: ⬇️  Low acceleration ({total_accel:.2f}g)")
        else:
            print(f"   Accel: ✅ Normal gravity ({total_accel:.2f}g)")
        print()
        
        # Visual angle indicator
        print("📊 VISUAL ANGLE REPRESENTATION")
        print("─" * 40)
        
        # Create a simple visual representation of Z angle
        z_normalized = int((z_angle + 180) / 360 * 36)  # Map -180:180 to 0:36
        angle_bar = "·" * 36
        angle_list = list(angle_bar)
        if 0 <= z_normalized < 36:
            angle_list[z_normalized] = "●"
        angle_display = "".join(angle_list)
        
        print(f"   Z-Angle:   [{angle_display}]")
        print(f"   Scale:   -180°                0°                +180°")
        print()
        
        # Sensor Health
        print("🔍 SENSOR HEALTH")
        print("─" * 40)
        
        # Check for potential issues
        health_status = []
        if abs(data['gyro_x']) > 50:
            health_status.append("⚠️  High X gyro reading")
        if abs(data['gyro_y']) > 50:
            health_status.append("⚠️  High Y gyro reading")
        if abs(data['gyro_z']) > 50:
            health_status.append("⚠️  High Z gyro reading")
        if total_accel > 2.0:
            health_status.append("⚠️  Very high acceleration")
        if total_accel < 0.5:
            health_status.append("⚠️  Very low acceleration")
        
        if health_status:
            for status in health_status:
                print(f"   {status}")
        else:
            print("   Status: ✅ All readings within normal range")
        
        print()
        print("🔄 Updating... (Press Ctrl+C to stop)")
        print("=" * 80)
    
    async def run_monitoring(self):
        """Run continuous monitoring loop"""
        self.running = True
        
        try:
            print("🚀 Starting real-time MPU6050 data visualization...")
            print("   Move and rotate the robot to see data changes")
            print("   Data will update every 50ms (20 Hz)")
            print()
            
            await asyncio.sleep(1)  # Give user time to read
            
            while self.running:
                try:
                    # Get sensor data
                    data = await self.mpu.update_angles()
                    
                    # Display the data
                    self.display_data(data)
                    
                    # Wait for next update
                    await asyncio.sleep(1.0 / self.update_rate)
                    
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    logger.error(f"Error during visualization: {e}")
                    await asyncio.sleep(0.1)
                    
        except KeyboardInterrupt:
            pass
        finally:
            self.running = False
            print("\n\n🛑 Visualization stopped")
            print("🧹 Cleaning up...")
            self.mpu.cleanup()
            print("✅ Cleanup complete")
    
    async def run_single_test(self):
        """Run a single reading test"""
        print("🔬 Single MPU6050 reading test...")
        
        data = await self.mpu.update_angles()
        
        print("\n📊 Single Reading Results:")
        print("─" * 30)
        print(f"Accel X: {data['accel_x']:+7.4f} g")
        print(f"Accel Y: {data['accel_y']:+7.4f} g")
        print(f"Accel Z: {data['accel_z']:+7.4f} g")
        print(f"Gyro X:  {data['gyro_x']:+7.3f} °/s")
        print(f"Gyro Y:  {data['gyro_y']:+7.3f} °/s")
        print(f"Gyro Z:  {data['gyro_z']:+7.3f} °/s")
        print(f"Roll:    {data['angle_x']:+7.2f}°")
        print(f"Pitch:   {data['angle_y']:+7.2f}°")
        print(f"Yaw:     {data['angle_z']:+7.2f}°")
        
        direction = self.get_direction_indicator(data['angle_z'])
        print(f"Direction: {direction}")

async def main():
    """Main function"""
    print("🤖 MPU6050 Data Visualizer for AiBot")
    print("=" * 50)
    
    # Parse command line arguments
    mode = "continuous"
    if len(sys.argv) > 1:
        if sys.argv[1] in ["single", "s"]:
            mode = "single"
        elif sys.argv[1] in ["help", "h", "--help", "-h"]:
            print("\nUsage:")
            print("  python mpu6050_data_visualizer.py           # Continuous visualization")
            print("  python mpu6050_data_visualizer.py single    # Single reading")
            print("  python mpu6050_data_visualizer.py help      # Show this help")
            return
    
    visualizer = MPU6050DataVisualizer()
    
    try:
        # Initialize the sensor
        if not await visualizer.initialize():
            print("❌ Failed to initialize sensor. Exiting...")
            return
        
        if mode == "single":
            await visualizer.run_single_test()
        else:
            await visualizer.run_monitoring()
            
    except KeyboardInterrupt:
        print("\n🛑 Visualization interrupted by user")
    except Exception as e:
        logger.error(f"Visualization failed: {e}")
        print(f"❌ Visualization failed: {e}")
    finally:
        print("👋 Visualization complete")

if __name__ == "__main__":
    asyncio.run(main())