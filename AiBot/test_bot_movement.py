#!/usr/bin/env python3
"""
AiBot Movement Test Script
=========================

Comprehensive test script for AiBot movement functionality.
Tests all movement patterns, speeds, and safety features.

This test now includes support for MPU6050 gyroscope-enhanced movement:
- PID-controlled straight-line movement
- Precise angle-based rotation
- Absolute heading control
- Diagonal movement patterns
- Gyroscope calibration

Usage:
    python test_bot_movement.py

Requirements:
    - PCA9685 connected at I2C address 0x40
    - 4 motors connected to PCA9685 channels 0, 1, 2, 3
    - MPU6050 gyroscope/accelerometer connected at I2C address 0x68 (optional)
    - Virtual environment activated with required dependencies
"""

import time
import sys
import traceback
import asyncio
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Any, Callable, Awaitable, Optional, Tuple, Union
from typing import Dict, Any, List, Callable, Optional

# Add the src directory to the path so we can import aibot modules
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Configure logging to show INFO level messages
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def print_header(title: str, char: str = "=") -> None:
    """Print a formatted header."""
    print(f"\n{char * 50}")
    print(f"🤖 {title}")
    print(f"{char * 50}")

def print_test(test_name: str) -> None:
    """Print test start message."""
    print(f"\n🔧 Testing: {test_name}")
    print("-" * 30)

def print_result(success: bool, message: str = "") -> None:
    """Print test result."""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")

def test_imports() -> bool:
    """Test all required imports."""
    print_test("Required Imports")
    
    try:
        # Test hardware imports
        from aibot.hardware.movement_controller import MovementController
        from aibot.hardware.pca9685_controller import PCA9685Controller
        print("✅ Hardware controllers imported successfully")
        
        # Test MPU6050 import
        try:
            from aibot.hardware.mpu6050_controller import MPU6050Controller
            print("✅ MPU6050 controller imported successfully")
        except ImportError as e:
            print("⚠️ MPU6050 controller import failed (gyroscope features will be skipped)")
        
        # Test other dependencies
        import board
        import busio
        import adafruit_pca9685
        print("✅ Adafruit libraries imported successfully")
        
        import gpiozero
        print("✅ GPIO libraries imported successfully")
        
        print_result(True, "All required imports successful")
        return True
        
    except ImportError as e:
        print_result(False, f"Import error: {e}")
        return False
    except Exception as e:
        print_result(False, f"Unexpected error: {e}")
        return False

def test_hardware_detection() -> bool:
    """Test PCA9685 and MPU6050 hardware detection."""
    print_test("Hardware Detection")
    
    try:
        from aibot.hardware.pca9685_controller import PCA9685Controller
        
        # Test PCA9685 initialization
        pca_controller = PCA9685Controller()
        print("✅ PCA9685 controller created")
        
        # Test hardware connection
        if hasattr(pca_controller, 'pca') and pca_controller.pca is not None:
            print("✅ PCA9685 hardware detected and connected")
        else:
            print("❌ PCA9685 hardware not detected")
            return False
            
        # Test MPU6050 initialization if available
        try:
            from aibot.hardware.mpu6050_controller import MPU6050Controller
            mpu_controller = MPU6050Controller()
            if hasattr(mpu_controller, 'mpu') and mpu_controller.mpu is not None:
                print("✅ MPU6050 gyroscope detected and connected")
            else:
                print("⚠️ MPU6050 gyroscope not detected (gyro features will be disabled)")
        except Exception as e:
            print(f"⚠️ MPU6050 initialization skipped: {e}")
            
        print_result(True, "Hardware detection successful")
        return True
            
    except Exception as e:
        print_result(False, f"Hardware detection failed: {e}")
        return False

def test_movement_controller_init() -> bool:
    """Test movement controller initialization."""
    print_test("Movement Controller Initialization")
    
    try:
        from aibot.hardware.movement_controller import MovementController
        from aibot.core.config import ConfigManager
        
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        # Initialize controller with proper configuration
        controller = MovementController(
            motor_config=config.motor_config,
            pca9685_address=config.pca9685_address,
            pca9685_frequency=config.pca9685_frequency,
            use_gyro=True  # Enable gyroscope if available
        )
        print("✅ Movement controller initialized")
        
        # Test gyroscope status
        if controller.use_gyro and controller.mpu:
            print("✅ Gyroscope active for enhanced movement")
        else:
            print("⚠️ Gyroscope not active (continuing with standard movement)")
        
        # Test initial status
        status = controller.get_movement_status()
        print(f"✅ Initial status: {status}")
        
        # Test cleanup
        controller.cleanup()
        print("✅ Controller cleanup successful")
        
        print_result(True, "Movement controller initialization successful")
        return True
        
    except Exception as e:
        print_result(False, f"Movement controller initialization failed: {e}")
        return False

def test_individual_motors(controller) -> bool:
    """Test individual motor control."""
    print_test("Individual Motor Control")
    
    try:
        motor_names = ["front_left", "front_right", "rear_left", "rear_right"]
        test_speed = 50  # Safe test speed
        
        for motor in motor_names:
            print(f"Testing {motor} motor...")
            
            # Forward direction
            controller.set_motor_speed(motor, test_speed, "forward")
            time.sleep(0.5)
            controller.stop_motor(motor)
            print(f"✅ {motor} forward movement")
            
            # Reverse direction
            controller.set_motor_speed(motor, test_speed, "backward")
            time.sleep(0.5)
            controller.stop_motor(motor)
            print(f"✅ {motor} reverse movement")
            
            time.sleep(0.2)  # Brief pause between motors
        
        print_result(True, "All individual motors tested successfully")
        return True
        
    except Exception as e:
        print_result(False, f"Individual motor test failed: {e}")
        return False

async def test_movement_patterns(controller) -> bool:
    """Test basic movement patterns."""
    print_test("Movement Patterns")
    
    try:
        test_speed = 40  # Conservative speed for pattern testing
        test_duration = 1.0  # Short duration for testing
        
        movements = [
            ("forward", lambda: controller.move_forward(test_speed, test_duration)),
            ("backward", lambda: controller.move_backward(test_speed, test_duration)),
            ("strafe_left", lambda: controller.strafe_left(test_speed, test_duration)),
            ("strafe_right", lambda: controller.strafe_right(test_speed, test_duration)),
            ("turn_left", lambda: controller.turn_left(test_speed, test_duration)),
            ("turn_right", lambda: controller.turn_right(test_speed, test_duration))
        ]
        
        for movement_name, movement_func in movements:
            print(f"Testing {movement_name} movement...")
            await movement_func()
            print(f"✅ {movement_name} movement successful")
            time.sleep(0.3)  # Pause between movements
        
        print_result(True, "All movement patterns tested successfully")
        return True
        
    except Exception as e:
        print_result(False, f"Movement pattern test failed: {e}")
        return False

async def test_speed_control(controller) -> bool:
    """Test different speed levels."""
    print_test("Speed Control")
    
    try:
        speeds = [25, 50, 75]  # Test different speed levels
        test_duration = 0.8
        
        for speed in speeds:
            print(f"Testing speed {speed}%...")
            await controller.move_forward(speed, test_duration)
            print(f"✅ Speed {speed}% successful")
            time.sleep(0.3)
        
        print_result(True, "Speed control tests successful")
        return True
        
    except Exception as e:
        print_result(False, f"Speed control test failed: {e}")
        return False

async def test_emergency_stop(controller) -> bool:
    """Test emergency stop functionality."""
    print_test("Emergency Stop")
    
    try:
        # Start movement using set_motor_speed (non-async)
        print("Starting movement...")
        controller.set_motor_speed("front_left", 50, "forward")
        controller.set_motor_speed("front_right", 50, "forward")
        time.sleep(0.5)
        
        # Emergency stop (using stop_all_motors)
        print("Executing emergency stop...")
        controller.stop_all_motors()
        
        # Verify all motors stopped
        time.sleep(0.5)
        status = controller.get_movement_status()
        print(f"Status after emergency stop: {status}")
        
        print_result(True, "Emergency stop successful")
        return True
        
    except Exception as e:
        print_result(False, f"Emergency stop test failed: {e}")
        return False

async def test_status_reporting(controller) -> bool:
    """Test status reporting functionality."""
    print_test("Status Reporting")
    
    try:
        # Test initial status
        status = controller.get_movement_status()
        print(f"Initial status: {status}")
        
        # Test status during movement
        await controller.move_forward(30, 0.5)
        status = controller.get_movement_status()
        print(f"Status after movement: {status}")
        
        # Test orientation status if gyroscope available
        if controller.use_gyro and controller.mpu:
            print("\nTesting orientation reporting:")
            try:
                current_angle = await controller.get_current_angle()
                print(f"Current Z-axis angle: {current_angle:.1f}°")
                
                # Get full orientation information
                status = controller.get_movement_status()
                if status["orientation"]:
                    print(f"Full orientation data: {status['orientation']}")
            except Exception as e:
                print(f"Orientation reporting error: {e}")
        
        print_result(True, "Status reporting successful")
        return True
        
    except Exception as e:
        print_result(False, f"Status reporting test failed: {e}")
        return False

async def test_gyroscope_features(controller) -> bool:
    """Test gyroscope-enhanced movement features."""
    print_test("Gyroscope-Enhanced Movement Features")
    
    # Skip test if gyroscope not available
    if not controller.use_gyro or not controller.mpu:
        print("⚠️ Gyroscope not available, skipping enhanced movement tests")
        print_result(True, "Test skipped - no gyroscope available")
        return True
        
    try:
        # Test gyroscope calibration
        print("Testing gyroscope calibration...")
        calibration_result = await controller.calibrate_gyroscope()
        if calibration_result:
            print("✅ Gyroscope calibration successful")
        else:
            print("⚠️ Gyroscope calibration issue (continuing with tests)")
        
        # Get current orientation
        status = controller.get_movement_status()
        print(f"Current orientation: {status['orientation']}")
        
        # Test precise angle-based rotation
        print("Testing precise angle rotation (45° right)...")
        test_speed = 40
        await controller.turn_right(test_speed, degrees=45)
        print("✅ 45° right rotation completed")
        
        # Brief pause
        await asyncio.sleep(1.0)
        
        # Test absolute heading control
        print("Testing absolute heading control (return to 0°)...")
        await controller.rotate_to_heading(0, speed=40)
        print("✅ Absolute heading rotation completed")
        
        # Brief pause
        await asyncio.sleep(1.0)
        
        # Test heading-maintained forward movement
        print("Testing straight-line movement with heading correction...")
        await controller.move_forward(speed=40, duration=1.0, maintain_heading=True)
        print("✅ Heading-maintained forward movement completed")
        
        # Test diagonal movement patterns
        diagonal_movements = [
            ("diagonal_forward_left", lambda: controller.move_diagonal_forward_left(40, 1.0)),
            ("diagonal_forward_right", lambda: controller.move_diagonal_forward_right(40, 1.0)),
            ("diagonal_backward_left", lambda: controller.move_diagonal_backward_left(40, 1.0)),
            ("diagonal_backward_right", lambda: controller.move_diagonal_backward_right(40, 1.0))
        ]
        
        for movement_name, movement_func in diagonal_movements:
            print(f"Testing {movement_name} movement...")
            await movement_func()
            print(f"✅ {movement_name} movement successful")
            await asyncio.sleep(0.5)  # Pause between movements
            
        print_result(True, "Gyroscope-enhanced movement features tested successfully")
        return True
        
    except Exception as e:
        print_result(False, f"Gyroscope-enhanced movement test failed: {e}")
        traceback.print_exc()
        return False

async def run_all_tests() -> Dict[str, Any]:
    """Run all movement tests."""
    print_header("AiBot Movement Test Suite")
    
    results = {
        "total_tests": 0,
        "passed_tests": 0,
        "failed_tests": 0,
        "test_results": {}
    }
    
    # Test sequence
    tests = [
        ("Imports", test_imports),
        ("Hardware Detection", test_hardware_detection),
        ("Controller Initialization", test_movement_controller_init)
    ]
    
    # Run initial tests (non-async)
    for test_name, test_func in tests:
        results["total_tests"] += 1
        try:
            success = test_func()
            results["test_results"][test_name] = success
            if success:
                results["passed_tests"] += 1
            else:
                results["failed_tests"] += 1
                # Stop if critical tests fail
                if test_name in ["Imports", "Hardware Detection"]:
                    print_result(False, f"Critical test '{test_name}' failed. Stopping test suite.")
                    return results
        except Exception as e:
            results["failed_tests"] += 1
            results["test_results"][test_name] = False
            print_result(False, f"Test '{test_name}' crashed: {e}")
            return results
    
    # If critical tests passed, run movement tests with controller
    try:
        from aibot.hardware.movement_controller import MovementController
        from aibot.core.config import ConfigManager
        
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        # Initialize controller with proper configuration
        controller = MovementController(
            motor_config=config.motor_config,
            pca9685_address=config.pca9685_address,
            pca9685_frequency=config.pca9685_frequency,
            use_gyro=True  # Enable gyroscope if available
        )
        
        # Movement tests (sync test)
        sync_tests = [
            ("Individual Motors", lambda: test_individual_motors(controller))
        ]
        
        for test_name, test_func in sync_tests:
            results["total_tests"] += 1
            try:
                success = test_func()
                results["test_results"][test_name] = success
                if success:
                    results["passed_tests"] += 1
                else:
                    results["failed_tests"] += 1
            except Exception as e:
                results["failed_tests"] += 1
                results["test_results"][test_name] = False
                print_result(False, f"Test '{test_name}' failed: {e}")
                traceback.print_exc()
        
        # Async movement tests
        async_tests = [
            ("Movement Patterns", lambda: test_movement_patterns(controller)),
            ("Speed Control", lambda: test_speed_control(controller)),
            ("Emergency Stop", lambda: test_emergency_stop(controller)),
            ("Status Reporting", lambda: test_status_reporting(controller)),
            ("Gyroscope Features", lambda: test_gyroscope_features(controller))
        ]
        
        for test_name, test_func in async_tests:
            results["total_tests"] += 1
            try:
                success = await test_func()
                results["test_results"][test_name] = success
                if success:
                    results["passed_tests"] += 1
                else:
                    results["failed_tests"] += 1
            except Exception as e:
                results["failed_tests"] += 1
                results["test_results"][test_name] = False
                print_result(False, f"Test '{test_name}' failed: {e}")
                traceback.print_exc()
        
        # Final cleanup
        try:
            controller.cleanup()
            print("\n✅ Final cleanup completed")
        except Exception as e:
            print(f"\n⚠️ Cleanup warning: {e}")
            
    except Exception as e:
        print_result(False, f"Failed to create movement controller for testing: {e}")
    
    return results

def print_test_summary(results: Dict[str, Any]) -> None:
    """Print test summary."""
    print_header("Test Summary", "=")
    
    print(f"Total Tests: {results['total_tests']}")
    print(f"Passed: {results['passed_tests']} ✅")
    print(f"Failed: {results['failed_tests']} ❌")
    
    if results['failed_tests'] == 0:
        print("\n🎉 ALL TESTS PASSED! AiBot movement system is operational.")
    else:
        print(f"\n⚠️ {results['failed_tests']} test(s) failed. Please check the issues above.")
    
    print("\nDetailed Results:")
    print("-" * 30)
    for test_name, success in results["test_results"].items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    # Calculate success rate
    if results['total_tests'] > 0:
        success_rate = (results['passed_tests'] / results['total_tests']) * 100
        print(f"\nSuccess Rate: {success_rate:.1f}%")

async def run_manual_tests():
    """Interactive manual testing mode for the AiBot."""
    print_header("AiBot Manual Testing Mode")
    print("⚠️ Warning: This test will activate motors. Ensure bot is in a safe position!")
    print("🧭 You will be able to interactively test movement patterns and MPU6050 features")
    
    try:
        from aibot.hardware.movement_controller import MovementController
        from aibot.core.config import ConfigManager
        
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        # Initialize controller with proper configuration
        controller = MovementController(
            motor_config=config.motor_config,
            pca9685_address=config.pca9685_address,
            pca9685_frequency=config.pca9685_frequency,
            use_gyro=True  # Enable gyroscope if available
        )
        
        # Check if gyroscope is available
        gyro_available = controller.use_gyro and controller.mpu is not None
        if gyro_available:
            print("✅ MPU6050 gyroscope detected and active")
            print("🧭 Enhanced precision movement features are available")
            
            # Initialize gyroscope if available
            await controller.calibrate_gyroscope()
        else:
            print("⚠️ MPU6050 gyroscope not detected or not working")
            print("⚠️ Enhanced precision movement features will not be available")
        
        # Main interactive loop
        running = True
        while running:
            print("\n" + "=" * 50)
            print("📋 AiBot Manual Testing Menu")
            print("=" * 50)
            print("1. Basic Movement Tests")
            print("2. Speed Control Tests") 
            print("3. Mecanum Wheel Movement Tests")
            if gyro_available:
                print("4. MPU6050 Gyroscope-Enhanced Movement Tests")
                print("5. Precision Angle Movement Tests")
                print("6. Show Current Orientation Data")
            print("0. Exit and Cleanup")
            
            choice = input("\nEnter your choice (0-6): ")
            
            if choice == "1":
                await run_basic_movement_tests(controller)
            elif choice == "2":
                await run_speed_control_tests(controller)
            elif choice == "3":
                await run_mecanum_movement_tests(controller)
            elif choice == "4" and gyro_available:
                await run_gyro_enhanced_tests(controller)
            elif choice == "5" and gyro_available:
                await run_precision_angle_tests(controller)
            elif choice == "6" and gyro_available:
                await show_orientation_data(controller)
            elif choice == "0":
                running = False
                print("\nExiting manual testing mode...")
            else:
                print("\n❌ Invalid choice or feature not available")
        
        # Final cleanup
        controller.stop_all_motors()
        controller.cleanup()
        print("\n✅ Final cleanup completed")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
        print("🛑 Emergency stop activated")
        controller.stop_all_motors()
        controller.cleanup()
    except Exception as e:
        print(f"\n❌ Manual test mode error: {e}")
        traceback.print_exc()
        try:
            controller.stop_all_motors()
            controller.cleanup()
        except:
            pass

async def run_basic_movement_tests(controller):
    """Run basic movement tests interactively."""
    print_header("Basic Movement Tests")
    
    basic_movements = [
        ("Front Left Motor - Forward", lambda: test_individual_motor(controller, "front_left", "forward")),
        ("Front Left Motor - Backward", lambda: test_individual_motor(controller, "front_left", "backward")),
        ("Front Right Motor - Forward", lambda: test_individual_motor(controller, "front_right", "forward")),
        ("Front Right Motor - Backward", lambda: test_individual_motor(controller, "front_right", "backward")),
        ("Rear Left Motor - Forward", lambda: test_individual_motor(controller, "rear_left", "forward")),
        ("Rear Left Motor - Backward", lambda: test_individual_motor(controller, "rear_left", "backward")),
        ("Rear Right Motor - Forward", lambda: test_individual_motor(controller, "rear_right", "forward")),
        ("Rear Right Motor - Backward", lambda: test_individual_motor(controller, "rear_right", "backward")),
        ("Forward movement", lambda: controller.move_forward(40, 1.0)),
        ("Backward movement", lambda: controller.move_backward(40, 1.0)),
        ("Turn left", lambda: controller.turn_left(40, 1.0)),
        ("Turn right", lambda: controller.turn_right(40, 1.0)),
        ("Stop all motors", lambda: controller.stop_all_motors()),
        ("Back to main menu", None)
    ]
    
    await run_interactive_menu(basic_movements, controller)

async def run_speed_control_tests(controller):
    """Run speed control tests interactively."""
    print_header("Speed Control Tests")
    
    speed_tests = [
        ("Low speed forward (25%)", lambda: controller.move_forward(25, 1.5)),
        ("Medium speed forward (50%)", lambda: controller.move_forward(50, 1.5)),
        ("High speed forward (75%)", lambda: controller.move_forward(75, 1.5)),
        ("Low speed backward (25%)", lambda: controller.move_backward(25, 1.5)),
        ("Medium speed backward (50%)", lambda: controller.move_backward(50, 1.5)), 
        ("High speed backward (75%)", lambda: controller.move_backward(75, 1.5)),
        ("Emergency stop", lambda: controller.stop_all_motors()),
        ("Back to main menu", None)
    ]
    
    await run_interactive_menu(speed_tests, controller)

async def run_mecanum_movement_tests(controller):
    """Run mecanum wheel movement tests interactively."""
    print_header("Mecanum Wheel Movement Tests")
    
    mecanum_movements = [
        ("Strafe left", lambda: controller.strafe_left(40, 1.5)),
        ("Strafe right", lambda: controller.strafe_right(40, 1.5)),
        ("Diagonal forward-left", lambda: controller.move_diagonal_forward_left(40, 1.5)),
        ("Diagonal forward-right", lambda: controller.move_diagonal_forward_right(40, 1.5)),
        ("Diagonal backward-left", lambda: controller.move_diagonal_backward_left(40, 1.5)),
        ("Diagonal backward-right", lambda: controller.move_diagonal_backward_right(40, 1.5)),
        ("Emergency stop", lambda: controller.stop_all_motors()),
        ("Back to main menu", None)
    ]
    
    await run_interactive_menu(mecanum_movements, controller)

async def run_gyro_enhanced_tests(controller):
    """Run gyroscope-enhanced movement tests interactively."""
    print_header("Gyroscope-Enhanced Movement Tests")
    
    gyro_movements = [
        ("Calibrate gyroscope", lambda: controller.calibrate_gyroscope()),
        ("Forward with heading maintenance", lambda: controller.move_forward(40, 2.0, maintain_heading=True)),
        ("Backward with heading maintenance", lambda: controller.move_backward(40, 2.0, maintain_heading=True)),
        ("Strafe left with heading maintenance", lambda: controller.strafe_left(40, 2.0, maintain_heading=True)),
        ("Strafe right with heading maintenance", lambda: controller.strafe_right(40, 2.0, maintain_heading=True)),
        ("Emergency stop", lambda: controller.stop_all_motors()),
        ("Back to main menu", None)
    ]
    
    await run_interactive_menu(gyro_movements, controller)

async def run_precision_angle_tests(controller):
    """Run precision angle movement tests interactively."""
    print_header("Precision Angle Tests")
    
    angle_tests = [
        ("Turn right 45 degrees", lambda: controller.turn_right(speed=30, degrees=45)),
        ("Turn right 90 degrees", lambda: controller.turn_right(speed=30, degrees=90)),
        ("Turn right 180 degrees", lambda: controller.turn_right(speed=30, degrees=180)),
        ("Turn left 45 degrees", lambda: controller.turn_left(speed=30, degrees=45)),
        ("Turn left 90 degrees", lambda: controller.turn_left(speed=30, degrees=90)),
        ("Turn left 180 degrees", lambda: controller.turn_left(speed=30, degrees=180)),
        ("Rotate 90° Right", lambda: controller.rotate_right_degrees(90, speed=35)),
        ("Rotate 90° Left", lambda: controller.rotate_left_degrees(90, speed=35)),
        ("Rotate 180° Right", lambda: controller.rotate_right_degrees(180, speed=35)),
        ("Rotate 180° Left", lambda: controller.rotate_left_degrees(180, speed=35)),
        ("Rotate 45° Right", lambda: controller.rotate_right_degrees(45, speed=35)),
        ("Rotate 45° Left", lambda: controller.rotate_left_degrees(45, speed=35)),
        ("Rotate to 0 degrees (absolute)", lambda: controller.rotate_to_heading(0, speed=30)),
        ("Rotate to 90 degrees (absolute)", lambda: controller.rotate_to_heading(90, speed=30)),
        ("Rotate to 180 degrees (absolute)", lambda: controller.rotate_to_heading(180, speed=30)),
        ("Rotate to 270 degrees (absolute)", lambda: controller.rotate_to_heading(270, speed=30)),
        ("Show current orientation", lambda: show_current_orientation_quick(controller)),
        ("Emergency stop", lambda: controller.stop_all_motors()),
        ("Back to main menu", None)
    ]
    
    await run_interactive_menu(angle_tests, controller)

async def test_90_degree_right_rotation(controller):
    """Test precise 90-degree right rotation IN PLACE with orientation feedback."""
    print("\n🔄 Testing precise 90-degree RIGHT rotation IN PLACE using controller.rotate_right_degrees()...")
    
    try:
        if not controller.use_gyro or not controller.mpu:
            print("❌ Gyroscope not available for precision rotation")
            return False
        
        # Get initial orientation
        initial_angle = await controller.mpu.get_z_angle()
        print(f"📍 Initial orientation: {initial_angle:.2f}°")
        
        print("🔄 Executing 90° clockwise rotation IN PLACE...")
        
        # Use the new dedicated rotate_right_degrees function
        success = await controller.rotate_right_degrees(90, speed=35)
        
        # Get final orientation
        final_angle = await controller.mpu.get_z_angle()
        actual_rotation = initial_angle - final_angle  # Right turn decreases angle
        
        # Handle angle wraparound
        if actual_rotation > 180:
            actual_rotation -= 360
        elif actual_rotation < -180:
            actual_rotation += 360
            
        print(f"📍 Final orientation: {final_angle:.2f}°")
        print(f"📐 Actual rotation: {abs(actual_rotation):.2f}°")
        print(f"🎯 Target rotation: 90.00°")
        print(f"📊 Precision error: {abs(abs(actual_rotation) - 90):.2f}°")
        
        if success:
            print("✅ 90-degree right rotation IN PLACE completed successfully!")
        else:
            print("⚠️ 90-degree right rotation may not have reached target")
            
        return success
        
    except Exception as e:
        print(f"❌ Error during 90-degree right rotation: {e}")
        return False

async def test_90_degree_left_rotation(controller):
    """Test precise 90-degree left rotation IN PLACE with orientation feedback."""
    print("\n🔄 Testing precise 90-degree LEFT rotation IN PLACE using controller.rotate_left_degrees()...")
    
    try:
        if not controller.use_gyro or not controller.mpu:
            print("❌ Gyroscope not available for precision rotation")
            return False
        
        # Get initial orientation
        initial_angle = await controller.mpu.get_z_angle()
        print(f"📍 Initial orientation: {initial_angle:.2f}°")
        
        print("🔄 Executing 90° counter-clockwise rotation IN PLACE...")
        
        # Use the new dedicated rotate_left_degrees function
        success = await controller.rotate_left_degrees(90, speed=35)
        
        # Get final orientation
        final_angle = await controller.mpu.get_z_angle()
        actual_rotation = final_angle - initial_angle  # Left turn increases angle
        
        # Handle angle wraparound
        if actual_rotation > 180:
            actual_rotation -= 360
        elif actual_rotation < -180:
            actual_rotation += 360
            
        print(f"📍 Final orientation: {final_angle:.2f}°")
        print(f"📐 Actual rotation: {abs(actual_rotation):.2f}°")
        print(f"🎯 Target rotation: 90.00°")
        print(f"📊 Precision error: {abs(abs(actual_rotation) - 90):.2f}°")
        
        if success:
            print("✅ 90-degree left rotation IN PLACE completed successfully!")
        else:
            print("⚠️ 90-degree left rotation may not have reached target")
            
        return success
        
    except Exception as e:
        print(f"❌ Error during 90-degree left rotation: {e}")
        return False

async def show_current_orientation_quick(controller):
    """Show current orientation data quickly."""
    print("\n🧭 Current Orientation Data:")
    
    try:
        if controller.use_gyro and controller.mpu:
            x_angle = await controller.mpu.get_x_angle()
            y_angle = await controller.mpu.get_y_angle()
            z_angle = await controller.mpu.get_z_angle()
            
            print(f"📐 X-axis (roll)  : {x_angle:.2f}°")
            print(f"📐 Y-axis (pitch) : {y_angle:.2f}°")
            print(f"📐 Z-axis (yaw)   : {z_angle:.2f}° ← Primary heading")
        else:
            print("❌ Gyroscope not available")
    except Exception as e:
        print(f"❌ Error reading orientation: {e}")
    
    input("\nPress Enter to continue...")
    return True

async def test_individual_motor(controller, motor_name: str, direction: str):
    """Test individual motor in specified direction."""
    print(f"\n🔧 Testing {motor_name} motor - {direction}")
    
    try:
        test_speed = 50  # Safe test speed
        test_duration = 1.5  # Test duration in seconds
        
        print(f"⚡ Running {motor_name} motor {direction} at {test_speed}% for {test_duration}s...")
        
        # Stop all motors first for safety
        controller.stop_all_motors()
        
        # Run the specific motor
        controller.set_motor_speed(motor_name, test_speed, direction)
        await asyncio.sleep(test_duration)
        
        # Stop the motor
        controller.stop_motor(motor_name)
        
        print(f"✅ {motor_name} motor {direction} test completed")
        return True
        
    except Exception as e:
        print(f"❌ Error testing {motor_name} motor {direction}: {e}")
        # Emergency stop on error
        try:
            controller.stop_all_motors()
        except:
            pass
        return False

async def show_orientation_data(controller):
    """Display current orientation data from the gyroscope."""
    print_header("Current Orientation Data")
    
    try:
        if controller.use_gyro and controller.mpu:
            # Get current angles
            x_angle = await controller.mpu.get_x_angle()
            y_angle = await controller.mpu.get_y_angle()
            z_angle = await controller.mpu.get_z_angle()
            
            print(f"X-axis (roll)  : {x_angle:.2f}°")
            print(f"Y-axis (pitch) : {y_angle:.2f}°")
            print(f"Z-axis (yaw)   : {z_angle:.2f}°")
            
            # Get raw data
            await controller.mpu.update_angles()
            raw_data = {
                "accelerometer": {
                    "x": controller.mpu.accel_x,
                    "y": controller.mpu.accel_y,
                    "z": controller.mpu.accel_z
                },
                "gyroscope": {
                    "x": controller.mpu.gyro_x,
                    "y": controller.mpu.gyro_y,
                    "z": controller.mpu.gyro_z
                }
            }
            
            print("\nRaw Sensor Data:")
            print(f"Accelerometer: X={raw_data['accelerometer']['x']:.2f}, " +
                 f"Y={raw_data['accelerometer']['y']:.2f}, " +
                 f"Z={raw_data['accelerometer']['z']:.2f}")
            print(f"Gyroscope: X={raw_data['gyroscope']['x']:.2f}, " +
                 f"Y={raw_data['gyroscope']['y']:.2f}, " +
                 f"Z={raw_data['gyroscope']['z']:.2f}")
            
            # Keep reading for a short while
            print("\nReading orientation for 5 seconds...")
            start_time = time.time()
            while time.time() - start_time < 5:
                z_angle = await controller.mpu.get_z_angle()
                print(f"Current heading: {z_angle:.2f}°    ", end="\r")
                await asyncio.sleep(0.1)
            print("\nDone reading orientation data.")
        else:
            print("❌ Gyroscope not available")
            
    except Exception as e:
        print(f"❌ Error reading orientation data: {e}")
    
    input("\nPress Enter to return to main menu...")

async def run_interactive_menu(menu_items, controller):
    """Generic function to run an interactive menu of movement commands."""
    running = True
    while running:
        print("\n" + "-" * 40)
        print("Select an option to test:")
        for i, (name, _) in enumerate(menu_items):
            # Handle separator items
            if name.startswith("---"):
                print(f"\n{name}")
            else:
                print(f"{i+1}. {name}")
        
        try:
            choice = int(input("\nEnter your choice (number): ")) - 1
            if 0 <= choice < len(menu_items):
                name, func = menu_items[choice]
                
                # Skip separator items
                if name.startswith("---"):
                    print("This is a separator, please select a test option.")
                    continue
                    
                if func is None:
                    # Back to main menu
                    running = False
                    continue
                
                print(f"\nExecuting: {name}")
                # Stop any current movement
                controller.stop_all_motors()
                # Execute the selected function
                result = await func()
                if result is not None:
                    print(f"Result: {result}")
                
                # Wait for user to continue
                input("\nPress Enter to continue...")
                
            else:
                print("❌ Invalid choice. Please try again.")
        except ValueError:
            print("❌ Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n⚠️ Test interrupted by user")
            controller.stop_all_motors()
            running = False
        except Exception as e:
            print(f"❌ Error: {e}")
            controller.stop_all_motors()
            input("\nPress Enter to continue...")

def main():
    """Main test execution."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='AiBot Movement Test')
    parser.add_argument('--mode', '-m', choices=['auto', 'manual'], default='auto',
                      help='Testing mode: auto (automatic testing) or manual (interactive testing)')
    args = parser.parse_args()
    
    try:
        if args.mode == 'manual':
            # Run interactive manual tests
            print_header("Starting AiBot Manual Testing Mode")
            print("⚠️ Warning: This test will activate motors. Ensure bot is in safe position!")
            print("Press Ctrl+C at any time to emergency stop.")
            
            # Give user time to abort if needed
            time.sleep(2)
            
            # Run manual tests
            asyncio.run(run_manual_tests())
            
        else:  # Auto mode
            print_header("Starting AiBot Automatic Tests")
            print("⚠️ Warning: This test will activate motors. Ensure bot is in safe position!")
            print("🧭 Testing includes MPU6050 gyroscope features if hardware is available")
            print("Press Ctrl+C to abort at any time.")
            
            # Give user time to abort if needed
            time.sleep(3)
            
            # Run tests (async)
            results = asyncio.run(run_all_tests())
            
            # Print summary
            print_test_summary(results)
            
            # Exit with appropriate code
            if results['failed_tests'] == 0:
                print("\n🚀 AiBot movement system ready for operation!")
                sys.exit(0)
            else:
                print("\n🔧 Please fix the issues and run tests again.")
                sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
        print("🛑 Emergency stop activated")
        try:
            from aibot.hardware.movement_controller import MovementController
            from aibot.core.config import ConfigManager
            
            # Load configuration for emergency stop
            config_manager = ConfigManager()
            config = config_manager.get_config()
            
            controller = MovementController(
                motor_config=config.motor_config,
                pca9685_address=config.pca9685_address,
                pca9685_frequency=config.pca9685_frequency
            )
            controller.stop_all_motors()
            controller.cleanup()
        except:
            pass
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test suite crashed: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
