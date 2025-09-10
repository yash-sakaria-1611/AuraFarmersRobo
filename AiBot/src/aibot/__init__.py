"""
AiBot - Intelligent Robot Control System
========================================

A modular AI-powered robot control system using Azure OpenAI and Semantic Kernel
for natural language command processing with LED and movement control capabilities.


Features:
- Natural language command processing
- LED control with GPIO integration
- Motor control with PCA9685 PWM driver
- 1-second auto-stop safety for all movements
- Mecanum wheel movement patterns
- WebSocket communication support
- Modular plugin architecture
"""

from .core.app import BotControlApp
from .core.config import ConfigManager as Config

__all__ = ["BotControlApp", "Config"]