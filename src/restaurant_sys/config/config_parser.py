"""
Configuration parser for restaurant management system.
Reads settings from .conf file and provides easy access to configuration values.
"""

import os
import configparser
from pathlib import Path
from typing import Any, Dict, Optional, Union


class ProjectConfigParser:
    """
    Configuration parser that reads settings from .conf file.
    Provides type-safe access to configuration values with defaults.
    """
    
    def __init__(self, config_file: str = ".conf"):
        """
        Initialize the configuration parser.
        
        Args:
            config_file: Path to the configuration file (default: .conf)
        """
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self) -> None:
        """
        Load configuration from the .conf file.
        """
        config_path = Path(__file__).parent / self.config_file
        
        if not config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}\n"
                f"Please create a .conf file based on .conf.example"
            )
        
        self.config.read(config_path, encoding='utf-8')
    
    def get(self, section: str, key: str, fallback: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Default value if key not found
            
        Returns:
            Configuration value or fallback
        """
        return self.config.get(section, key, fallback=fallback)
    
    def get_boolean(self, section: str, key: str, fallback: bool = False) -> bool:
        """
        Get a boolean configuration value.
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Default boolean value if key not found
            
        Returns:
            Boolean configuration value or fallback
        """
        return self.config.getboolean(section, key, fallback=fallback)
    
    def get_int(self, section: str, key: str, fallback: int = 0) -> int:
        """
        Get an integer configuration value.
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Default integer value if key not found
            
        Returns:
            Integer configuration value or fallback
        """
        return self.config.getint(section, key, fallback=fallback)
    
    def get_float(self, section: str, key: str, fallback: float = 0.0) -> float:
        """
        Get a float configuration value.
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Default float value if key not found
            
        Returns:
            Float configuration value or fallback
        """
        return self.config.getfloat(section, key, fallback=fallback)
    
    def get_list(self, section: str, key: str, fallback: list = None, separator: str = ',') -> list:
        """
        Get a list configuration value.
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Default list value if key not found
            separator: String separator for splitting values
            
        Returns:
            List configuration value or fallback
        """
        if fallback is None:
            fallback = []
        
        value = self.get(section, key, fallback='')
        if not value:
            return fallback
        
        return [item.strip() for item in value.split(separator) if item.strip()]
    
    def get_database_config(self):
        """
        Get database configuration as a dictionary.

        Returns:
         dict: Django DATABASES['default'] configuration
        """
        # Read ENGINE from [DATABASE] section (postgresql / sqlite3 / mysql / oracle)
        engine = self.get("DATABASE", "ENGINE", "sqlite3")

        # Map short names to Django backends
        engine_mapping = {
            "postgresql": "django.db.backends.postgresql",
            "mysql": "django.db.backends.mysql",
            "sqlite3": "django.db.backends.sqlite3",
            "oracle": "django.db.backends.oracle",
        }

        django_engine = engine_mapping.get(engine.lower(), "django.db.backends.sqlite3")

        # Base config (always has ENGINE + NAME)
        config = {
            "ENGINE": django_engine,
            # NAME will come from your .conf; default only matters if missing
            "NAME": self.get("DATABASE", "NAME", "db.sqlite3"),
        }

        # For non-SQLite, add USER/PASSWORD/HOST/PORT
        if django_engine != "django.db.backends.sqlite3":
            config.update({
                "USER": self.get("DATABASE", "USER", ""),
                "PASSWORD": self.get("DATABASE", "PASSWORD", ""),
                "HOST": self.get("DATABASE", "HOST", "localhost"),
                "PORT": self.get("DATABASE", "PORT", "5432"),
            })

        return config

    
    def get_logging_config(self):
        """
        Get logging configuration as a dictionary.
        
        Returns:
            Dictionary containing logging configuration
        """
        log_level = self.get('LOGGING', 'LEVEL', 'INFO')
        log_file = self.get('LOGGING', 'FILE_PATH', 'logs/restaurant_system.log')
        max_file_size = self.get_int('LOGGING', 'MAX_FILE_SIZE', 10) * 1024 * 1024  # Convert MB to bytes
        backup_count = self.get_int('LOGGING', 'BACKUP_COUNT', 5)
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        date_format = "%Y-%m-%d %H:%M:%S"
        
        # Ensure logs directory exists
        log_path = Path(__file__).parent / log_file
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        return {
            'version': 1,
            'disable_existing_loggers': False,
            'formatters': {
                'verbose': {
                    'format': log_format,
                    'datefmt': date_format,
                },
                'simple': {
                    'format': '%(levelname)s %(message)s'
                },
            },
            'handlers': {
                'file': {
                    'level': log_level,
                    'class': 'logging.handlers.RotatingFileHandler',
                    'filename': str(log_path),
                    'maxBytes': max_file_size,
                    'backupCount': backup_count,
                    'formatter': 'verbose',
                },
                'console': {
                    'level': log_level,
                    'class': 'logging.StreamHandler',
                    'formatter': 'simple',
                },
            },
            'loggers': {
                'django': {
                    'handlers': ['file', 'console'],
                    'level': log_level,
                    'propagate': True,
                },
                'restaurant_sys': {
                    'handlers': ['file', 'console'],
                    'level': log_level,
                    'propagate': True,
                },
            },
        }
    
    def get_environment_config(self):
        """
        Get environment configuration as a dictionary.
        
        Returns:
            Dictionary containing environment configuration
        """
        return {
            'ENVIRONMENT': self.get('ENVIRONMENT', 'ENVIRONMENT', 'development'),
            'DEBUG': self.get_boolean('ENVIRONMENT', 'DEBUG', True),
            'SECRET_KEY': self.get('ENVIRONMENT', 'SECRET_KEY', ''),
            'ALLOWED_HOSTS': self.get_list('ENVIRONMENT', 'ALLOWED_HOSTS', []),
        }
    
    def get_security_config(self) -> Dict[str, Any]:
        """
        Get security configuration as a dictionary.
        
        Returns:
            Dictionary containing security configuration
        """
        return {
            'SESSION_COOKIE_AGE': self.get_int('SECURITY', 'SESSION_COOKIE_AGE', 1209600),
            'CSRF_COOKIE_AGE': self.get_int('SECURITY', 'CSRF_COOKIE_AGE', 31449600),
            'PASSWORD_RESET_TIMEOUT': self.get_int('SECURITY', 'PASSWORD_RESET_TIMEOUT', 259200),
        }
    
    def get_development_config(self):
        """
        Get development configuration as a dictionary.
        
        Returns:
            Dictionary containing development configuration
        """
        return {
            'DEBUG_TOOLBAR': self.get_boolean('DEVELOPMENT', 'DEBUG_TOOLBAR', True),
            'SQL_LOGGING': self.get_boolean('DEVELOPMENT', 'SQL_LOGGING', True),
            'PERFORMANCE_MONITORING': self.get_boolean('DEVELOPMENT', 'PERFORMANCE_MONITORING', True),
            'DEV_HOST': self.get('DEVELOPMENT', 'DEV_HOST', '127.0.0.1'),
            'DEV_PORT': self.get_int('DEVELOPMENT', 'DEV_PORT', 8000),
        }


# Configuration instance
config_instance = ProjectConfigParser()
