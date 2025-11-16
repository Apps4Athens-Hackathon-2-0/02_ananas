"""
AGENT module - AI agent orchestrator.

This module contains the main InformationAgent class that coordinates
tool usage and information gathering using Google Gemini AI.
"""

from .agent import InformationAgent, create_agent
from .tools import SearchTools, TOOL_DEFINITIONS

__all__ = [
    'InformationAgent',
    'create_agent',
    'SearchTools',
    'TOOL_DEFINITIONS',
]
