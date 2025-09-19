"""
Configuration package for restaurant management system.
Contains all configuration-related files and utilities.
"""

from .config_parser import config_instance, ProjectConfigParser

__all__ = ['config_instance', 'ProjectConfigParser']
