# Configuration Folder

This folder contains all configuration-related files for the restaurant management system.

## Files

- **`.conf`** - Your actual configuration file (excluded from git)
- **`.conf.example`** - Template for developers to copy and customize
- **`config_parser.py`** - Python module to read and parse configuration files
- **`setup_config.py`** - Script to help developers set up their configuration
- **`CONFIGURATION.md`** - Detailed configuration documentation
- **`README_CONFIG.md`** - Quick start guide

## Quick Start

1. **Copy the example configuration:**
   ```bash
   cp .conf.example .conf
   ```

2. **Edit the `.conf` file** with your specific settings

3. **Run the application** - it will automatically use your configuration

## Usage

The configuration is automatically loaded in Django settings. You can also access it directly:

```python
from config import config

# Get a configuration value
debug_mode = config.get_boolean('ENVIRONMENT', 'DEBUG', False)
```

## Documentation

- See `CONFIGURATION.md` for detailed documentation
- See `README_CONFIG.md` for quick start guide
- Use `python manage.py check_config` to validate your configuration
