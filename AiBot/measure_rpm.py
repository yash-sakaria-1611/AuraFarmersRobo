#!/usr/bin/env python3
"""
RPM Measurement Script for Motor Calibration

This script runs the bot for 1 second at different power levels
and calculates RPM based on distance traveled.

Usage:
- Position the bot at the starting point.
- The script will run the motors for 1 second.
- Measure the distance traveled and input it when prompted.
- The script calculates and displays the RPM for each power level.

Requirements:
- Clear space for the bot to move.
- Ruler or tape measure to measure distance.
- Mark the starting position.

Author: [Your Name]
Date: [Date]
"""

import time
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.aibot.core.config import ConfigManager
from src.aibot.hardware.movement_controller import MovementController

class RPMCalibrator:
    """Tool to measure and calibrate motor RPM at different power levels"""
    
    def __init__(self):
        self.movement_controller = None
        self.rpm_measurements = {}
        
    def initialize(self):
        """Initialize the movement controller"""
        try:
            print("🔄 Initializing movement controller...")
            
            config_manager = ConfigManager()
            config = config_manager.get_config()
            
            self.movement_controller = MovementController(config)
            print("✅ Movement controller initialized")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        if self.movement_controller:
            self.movement_controller.stop_all_motors()
            print("🧹 Motors stopped and cleaned up")
    
    def measure_rpm_distance(self, power_level: int) -> float:
        """Measure RPM by running bot for 1 second and measuring distance"""
        print(f"Testing at {power_level}% power...")
        
        # Get wheel circumference from config
        wheel_diameter = 60  # mm (from config)
        wheel_circumference = 3.14159 * wheel_diameter  # mm
        
        print(f"Wheel diameter: {wheel_diameter}mm, circumference: {wheel_circumference:.1f}mm")
        
        input("Position bot at starting point. Press Enter when ready...")
        
        print("🔄 Starting motors...")
        self.movement_controller._execute_forward(power_level)
        
        print("⏱️  Running for 1 second...")
        time.sleep(1)
        
        self.movement_controller.stop_all_motors()
        print("⏹️  Motors stopped")
        
        # Get distance measurement
        while True:
            try:
                distance_cm = float(input("Distance traveled (in cm): "))
                if distance_cm <= 0:
                    print("❌ Distance must be positive. Try again.")
                    continue
                break
            except ValueError:
                print("❌ Invalid input. Enter a number.")
        
        # Convert cm to mm for calculations
        distance_mm = distance_cm * 10
        
        # Calculate RPM
        rotations = distance_mm / wheel_circumference
        rpm = rotations * 60  # rotations per second * 60 = RPM
        
        print(f"� Distance: {distance_mm:.1f}mm, Rotations: {rotations:.2f}, RPM: {rpm:.1f}")
        
        return rpm
    
    def run_rpm_calibration(self):
        """Run RPM calibration by testing bot at different speeds for 1 second each"""
        print("🎯 MOTOR RPM CALIBRATION")
        print("=" * 40)
        print("This tool will run the bot for 1 second at different power levels.")
        print("You measure the distance traveled and we calculate the RPM.")
        print()
        print("Requirements:")
        print("- Clear space (at least 50cm) for the bot to move")
        print("- Ruler or tape measure to measure distance")
        print("- Mark the starting position")
        print()
        
        # Test different power levels
        test_powers = [30, 40, 50, 60, 70, 80, 90, 100]
        
        print(f"Will test power levels: {test_powers}")
        print("Each test runs for exactly 1 second.")
        
        if input("Ready to start? (y/n): ").lower() != 'y':
            return
        
        # Run tests
        for i, power in enumerate(test_powers, 1):
            print(f"\n🔄 Test {i}/{len(test_powers)} - {power}% Power")
            print("-" * 30)
            
            rpm = self.measure_rpm_distance(power)
            self.rpm_measurements[power] = rpm
            
            # Wait between tests
            if i < len(test_powers):
                print("\nWaiting 5 seconds before next test...")
                print("Reposition the bot at starting point if needed.")
                time.sleep(5)
        
        # Generate results
        self.generate_rpm_config()
    
    def generate_rpm_config(self):
        """Generate updated configuration with measured RPM values"""
        if not self.rpm_measurements:
            print("❌ No RPM measurements to analyze")
            return
        
        print("\n🎉 CALIBRATION COMPLETE!")
        print("=" * 40)
        
        # Display results
        print("📊 Measured RPM Values:")
        print("Power%  |  RPM")
        print("--------|-------")
        for power in sorted(self.rpm_measurements.keys()):
            rpm = self.rpm_measurements[power]
            print(f"{power:>5}%  |  {rpm:>5.1f}")
        
        # Generate config for missing power levels (interpolation)
        all_powers = list(range(0, 101, 10))
        interpolated_mapping = {}
        
        # Add 0% power
        interpolated_mapping[0] = 0
        
        # Add measured values
        for power, rpm in self.rpm_measurements.items():
            interpolated_mapping[power] = int(round(rpm))
        
        # Simple interpolation for missing values
        measured_powers = sorted(self.rpm_measurements.keys())
        for power in all_powers:
            if power not in interpolated_mapping and power > 0:
                # Find closest measured values
                lower = max([p for p in measured_powers if p < power], default=0)
                upper = min([p for p in measured_powers if p > power], default=100)
                
                if lower == 0:
                    # Extrapolate from first measurement
                    first_power = measured_powers[0]
                    first_rpm = self.rpm_measurements[first_power]
                    interpolated_mapping[power] = int(round((power / first_power) * first_rpm))
                elif upper == 100:
                    # Extrapolate from last measurement
                    last_power = measured_powers[-1]
                    last_rpm = self.rpm_measurements[last_power]
                    interpolated_mapping[power] = int(round((power / last_power) * last_rpm))
                else:
                    # Interpolate between two points
                    lower_rpm = self.rpm_measurements[lower]
                    upper_rpm = self.rpm_measurements[upper]
                    ratio = (power - lower) / (upper - lower)
                    interpolated_mapping[power] = int(round(lower_rpm + ratio * (upper_rpm - lower_rpm)))
        
        # Generate config
        print(f"\n🔧 CONFIGURATION FOR aibot_config.py:")
        print("=" * 40)
        print("MOTOR_PERFORMANCE = {")
        print(f'    "power_to_rpm_mapping": {{')
        
        for power in sorted(all_powers):
            rpm = interpolated_mapping.get(power, 0)
            measured = " # measured" if power in self.rpm_measurements else " # interpolated"
            print(f'        {power}: {rpm},{measured}')
        
        print('    },')
        print('    "efficiency_factor": 0.85,')
        print('    "load_factor": 0.90,')
        print('    "acceleration_time": 0.1,')
        print('    "deceleration_time": 0.05')
        print('}')
        
        # Save to file
        filename = f"rpm_calibration_{int(time.time())}.txt"
        with open(filename, 'w') as f:
            f.write("# RPM Calibration Results\n")
            f.write(f"# Generated on: {time.ctime()}\n\n")
            f.write("MOTOR_PERFORMANCE = {\n")
            f.write('    "power_to_rpm_mapping": {\n')
            for power in sorted(all_powers):
                rpm = interpolated_mapping.get(power, 0)
                measured = " # measured" if power in self.rpm_measurements else " # interpolated"
                f.write(f'        {power}: {rpm},{measured}\n')
            f.write('    },\n')
            f.write('    "efficiency_factor": 0.85,\n')
            f.write('    "load_factor": 0.90,\n')
            f.write('    "acceleration_time": 0.1,\n')
            f.write('    "deceleration_time": 0.05\n')
            f.write('}\n')
        
        print(f"\n💾 Results saved to: {filename}")
        print("\n📝 Next steps:")
        print("1. Copy the MOTOR_PERFORMANCE section above")
        print("2. Replace it in config/aibot_config.py")
        print("3. Test with your distance movement functions")
    
def main():
    """Main RPM calibration function"""
    calibrator = RPMCalibrator()
    
    try:
        if not calibrator.initialize():
            return
        
        print("🤖 Motor RPM Calibration Tool")
        print("=" * 40)
        print("This tool will run your bot at different speeds")
        print("for 1 second each and calculate RPM from distance.")
        print()
        
        calibrator.run_rpm_calibration()
        
    except KeyboardInterrupt:
        print("\n⏹️  Calibration interrupted")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        calibrator.cleanup()


if __name__ == "__main__":
    main()