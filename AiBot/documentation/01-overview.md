# AiBot - Overview

## 🎯 Project Overview

AiBot is an advanced robotics control system that combines artificial intelligence with hardware control to create an intelligent robot that responds to natural language commands. Built for Raspberry Pi 5, it supports mecanum wheel movement patterns, making it perfect for educational robotics, research, and prototyping.

## ✨ Key Features

- **🤖 Natural Language Processing**: Uses Azure AI Foundry LLM for understanding voice/text commands
- **🚗 Movement Control**: PCA9685 PWM driver for precise motor control with mecanum wheel support
- **📷 Camera Control**: SG90 servo-based pan-tilt camera control with smooth movements and tracking
- **🦾 Robotic Arm & Gripper**: Servo-controlled robotic arm with vertical movement and precision gripper for object manipulation
- **🔍 Object Detection**: Hailo NPU-powered object detection, distance estimation, and tracking with 80+ object classes
- **🔎 Intelligent Object Search**: Smart scanning system that hunts for objects across 180° field of view
- **🌍 Environmental Scanning**: Panoramic 180° scanning with automated object detection at each position
- **🛡️ Safety Features**: 1-second auto-stop mechanism for all movements with servo position safety limits
- **🌐 Dual Operation Modes**: Interactive terminal mode and WebSocket orchestrator mode
- **🔌 Modular Architecture**: Plugin-based system using Semantic Kernel for easy extensibility
- **⚙️ Centralized Configuration**: Single configuration file for all hardware and software settings
- **🔄 WebSocket Communication**: Real-time bidirectional communication with orchestrator services
- **🎭 Mock Orchestrator**: Reference implementation for building custom orchestrator systems
- **📊 Comprehensive Testing**: Full test suite with hardware diagnostics
- **🧠 Command Analysis**: Advanced prompt agent for command classification and instruction generation

## Project Goals

AiBot aims to provide:
- An educational platform for learning robotics and AI integration
- A research foundation for advanced robotics experiments
- A prototyping base for commercial robotics applications
- A showcase of modern software architecture in robotics
