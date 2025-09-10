#!/usr/bin/env python3
"""
Test script for ultrasonic sensor functionality
Tests the HC-SR04 ultrasonic sensor controller and plugin
"""

import asyncio
import logging
import sys
import time
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from aibot.hardware.ultrasonic_controller import UltrasonicController
from aibot.plugins.ultrasonic_sensor_plugin import UltrasonicSensorPlugin

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_ultrasonic_controller():
    """Test the ultrasonic controller directly"""
    print("🔍 Testing Ultrasonic Controller")
    print("=" * 50)
    
    # Initialize controller
    controller = UltrasonicController(trigger_pin=27, echo_pin=17)
    
    try:
        # Test initialization
        if not controller.initialize():
            print("❌ Failed to initialize ultrasonic controller")
            print("💡 Troubleshooting tips:")
            print("   - Check GPIO connections: Trigger=GPIO27, Echo=GPIO17")
            print("   - Ensure HC-SR04 VCC connected to 5V, GND to ground")
            print("   - Run with sudo if permission errors")
            return False
        
        print("✅ Controller initialized successfully")
        print("💡 Sensor hardware info:")
        print(f"   - Trigger Pin: GPIO {controller.trigger_pin}")
        print(f"   - Echo Pin: GPIO {controller.echo_pin}")
        print(f"   - GPIO Library: lgpio (Pi 5 compatible)")
        
        # Test raw pulse timing first
        print("\n🔧 Testing raw sensor response...")
        raw_distance = controller.measure_distance()
        if raw_distance is not None:
            print(f"✅ Raw measurement: {raw_distance}cm")
            if 0.1 <= raw_distance <= 1:
                print("⚠️ Very close reading detected (<1cm) - normal if object is right against sensor")
            elif raw_distance > 400:
                print("⚠️ Very far reading (>400cm) - sensor may be measuring distant wall/ceiling")
        else:
            print("❌ No raw measurement - check wiring and power")
            print("💡 Common issues:")
            print("   - Loose wire connections")
            print("   - Insufficient power to HC-SR04 (needs 5V)")
            print("   - Echo pin not connected properly")
            return False
        
        # Test single reading
        print("\n📏 Testing single distance reading...")
        distance = controller.get_distance_cm()
        if distance is not None:
            print(f"✅ Single reading: {distance}cm")
            if distance < 2:
                print("ℹ️ Very close reading - check if object is near sensor")
            elif distance > 400:
                print("ℹ️ Very far reading - sensor may be measuring ceiling/far wall")
        else:
            print("❌ Failed to get single reading - sensor may not be connected properly")
        
        # Test multiple readings
        print("\n📊 Testing multiple readings (5 samples)...")
        readings = controller.get_multiple_readings(num_readings=5, delay=0.1)
        print(f"✅ Got {len(readings)} readings: {readings}")
        if len(readings) == 0:
            print("ℹ️ No valid readings - check sensor connection and ensure object is 2-400cm away")
        elif all(r < 2 for r in readings):
            print("ℹ️ All readings very close - something may be right in front of sensor")
        
        # Test filtered reading
        print("\n🔄 Testing filtered reading...")
        filtered_distance = controller.get_filtered_distance(num_readings=5, filter_method="median")
        if filtered_distance is not None:
            print(f"✅ Filtered reading (median): {filtered_distance}cm")
        else:
            print("❌ Failed to get filtered reading - try moving sensor or object to get 2-400cm range")
        
        # Test obstacle detection
        print("\n⚠️ Testing obstacle detection (30cm threshold)...")
        obstacle = controller.is_obstacle_detected(threshold_cm=30.0, num_readings=3)
        print(f"✅ Obstacle detected: {obstacle}")
        
        # Test sensor statistics
        print("\n📈 Testing sensor statistics...")
        stats = controller.get_sensor_stats()
        print(f"✅ Sensor stats: {stats}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing controller: {e}")
        return False
    
    finally:
        controller.cleanup()


async def test_ultrasonic_plugin():
    """Test the ultrasonic plugin"""
    print("\n🔌 Testing Ultrasonic Plugin")
    print("=" * 50)
    
    try:
        # Initialize plugin
        plugin = UltrasonicSensorPlugin()
        print("✅ Plugin initialized successfully")
        
        # Test get_distance function
        print("\n📏 Testing get_distance function...")
        distance_result = await plugin.get_distance(unit="cm", filtered=True)
        print(f"✅ Distance result: {distance_result}")
        
        # Test check_obstacle function
        print("\n⚠️ Testing check_obstacle function...")
        obstacle_result = await plugin.check_obstacle(threshold_cm=30.0, confidence_readings=3)
        print(f"✅ Obstacle check: {obstacle_result}")
        
        # Test scan_distance function
        print("\n🔍 Testing scan_distance function...")
        scan_result = await plugin.scan_distance(num_readings=5, delay_ms=100)
        print(f"✅ Distance scan:\n{scan_result}")
        
        # Test get_sensor_status function
        print("\n📊 Testing get_sensor_status function...")
        status_result = plugin.get_sensor_status()
        print(f"✅ Sensor status:\n{status_result}")
        
        # Test test_sensor function
        print("\n🧪 Testing test_sensor function...")
        test_result = await plugin.test_sensor()
        print(f"✅ Sensor test:\n{test_result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing plugin: {e}")
        return False
    
    finally:
        plugin.cleanup()


async def real_time_monitoring():
    """Real-time distance monitoring"""
    print("\n📡 Real-time Distance Monitoring")
    print("=" * 50)
    print("Press Ctrl+C to stop monitoring")
    
    controller = UltrasonicController(trigger_pin=27, echo_pin=17)
    
    try:
        if not controller.initialize():
            print("❌ Failed to initialize controller for monitoring")
            return
        
        while True:
            distance = controller.get_distance_cm()
            if distance is not None:
                # Create visual representation
                bars = min(50, int(distance / 2))  # Scale to 50 chars max
                bar_display = "█" * bars + "░" * (50 - bars)
                
                # Status indicator
                if distance < 10:
                    status = "🔴 VERY CLOSE"
                elif distance < 30:
                    status = "🟡 CLOSE"
                elif distance < 100:
                    status = "🟢 CLEAR"
                else:
                    status = "🔵 FAR"
                
                print(f"\r{status} {distance:6.1f}cm |{bar_display}|", end="", flush=True)
            else:
                print(f"\r❌ NO READING     |{'░' * 50}|", end="", flush=True)
            
            await asyncio.sleep(0.2)
    
    except KeyboardInterrupt:
        print("\n\n👋 Monitoring stopped by user")
    except Exception as e:
        print(f"\n❌ Error during monitoring: {e}")
    finally:
        controller.cleanup()


def print_menu():
    """Print test menu options"""
    print("\n🤖 Ultrasonic Sensor Test Menu")
    print("=" * 40)
    print("1. Test Controller Functions")
    print("2. Test Plugin Functions")
    print("3. Real-time Monitoring")
    print("4. Run All Tests")
    print("5. Exit")
    print("=" * 40)


async def main():
    """Main test function"""
    print("🔍 Ultrasonic Sensor Test Suite")
    print("HC-SR04 Sensor Configuration:")
    print("• Trigger Pin: GPIO 27")
    print("• Echo Pin: GPIO 17")
    print("• Expected Range: 2-400cm")
    
    while True:
        print_menu()
        
        try:
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == "1":
                success = await test_ultrasonic_controller()
                if success:
                    print("\n✅ Controller tests completed successfully!")
                else:
                    print("\n❌ Controller tests failed!")
            
            elif choice == "2":
                success = await test_ultrasonic_plugin()
                if success:
                    print("\n✅ Plugin tests completed successfully!")
                else:
                    print("\n❌ Plugin tests failed!")
            
            elif choice == "3":
                await real_time_monitoring()
            
            elif choice == "4":
                print("\n🧪 Running all tests...")
                controller_success = await test_ultrasonic_controller()
                plugin_success = await test_ultrasonic_plugin()
                
                if controller_success and plugin_success:
                    print("\n🎉 All tests passed successfully!")
                else:
                    print("\n❌ Some tests failed!")
            
            elif choice == "5":
                print("\n👋 Exiting test suite...")
                break
            
            else:
                print("\n❌ Invalid choice. Please enter 1-5.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Test suite interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Test suite terminated by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)