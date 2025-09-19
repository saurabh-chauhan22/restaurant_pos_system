# Configuration Management

This project uses a `.conf` file-based configuration system to manage settings for different environments and developers.

## Quick Start

1. **Copy the example configuration:**
   ```bash
   cp config/.conf.example config/.conf
   ```

2. **Edit the `.conf` file** with your specific settings (database credentials, etc.)

3. **Run the application** - it will automatically use your configuration

## Configuration File Structure

The `.conf` file is organized into sections:

### Environment Settings (`[ENVIRONMENT]`)
- `ENVIRONMENT`: Environment type (development, staging, production)
- `DEBUG`: Enable/disable debug mode
- `SECRET_KEY`: Django secret key
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts

### Database Settings (`[DATABASE]`)
- `ENGINE`: Database engine (postgresql, sqlite3, mysql)
- `NAME`: Database name
- `USER`: Database username
- `PASSWORD`: Database password
- `HOST`: Database host
- `PORT`: Database port

### Logging Settings (`[LOGGING]`)
- `LEVEL`: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `FILE_PATH`: Log file path
- `MAX_FILE_SIZE`: Maximum log file size in MB
- `BACKUP_COUNT`: Number of backup log files to keep
- `FORMAT`: Log message format
- `DATE_FORMAT`: Date format for logs

### Email Settings (`[EMAIL]`)
- `BACKEND`: Email backend (console, smtp, file)
- `SMTP_HOST`: SMTP server host
- `SMTP_PORT`: SMTP server port
- `SMTP_USER`: SMTP username
- `SMTP_PASSWORD`: SMTP password
- `SMTP_USE_TLS`: Use TLS for SMTP

### Security Settings (`[SECURITY]`)
- `SESSION_COOKIE_AGE`: Session cookie age in seconds
- `CSRF_COOKIE_AGE`: CSRF cookie age in seconds
- `PASSWORD_RESET_TIMEOUT`: Password reset timeout in seconds

### Development Settings (`[DEVELOPMENT]`)
- `DEBUG_TOOLBAR`: Enable Django Debug Toolbar
- `SQL_LOGGING`: Enable SQL query logging
- `PERFORMANCE_MONITORING`: Enable performance monitoring
- `DEV_HOST`: Development server host
- `DEV_PORT`: Development server port

## Usage in Code

The configuration is automatically loaded in `settings.py`. You can also access it directly in your code:

```python
from config import config

# Get a simple value
debug_mode = config.get_boolean('ENVIRONMENT', 'DEBUG', False)

# Get a list value
allowed_hosts = config.get_list('ENVIRONMENT', 'ALLOWED_HOSTS', [])

# Get database configuration
db_config = config.get_database_config()

# Get logging configuration
logging_config = config.get_logging_config()
```

## Environment-Specific Configurations

### Development
- Debug mode enabled
- SQL query logging enabled
- Debug toolbar enabled
- Detailed logging

### Production
- Debug mode disabled
- Minimal logging
- Security settings optimized
- Performance monitoring

## Security Notes

- **Never commit `.conf` files** to version control
- Use strong, unique secret keys for production
- Keep database credentials secure
- Use environment variables for sensitive data in production

## Troubleshooting

### Configuration File Not Found
If you get a "Configuration file not found" error:
1. Make sure you've copied `config/.conf.example` to `config/.conf`
2. Check that the `.conf` file is in the correct location (`restaurant_sys/config/.conf`)

### Database Connection Issues
1. Verify your database credentials in the `[DATABASE]` section
2. Ensure your database server is running
3. Check that the database exists

### Logging Issues
1. Ensure the logs directory exists and is writable
2. Check the log file path in the `[LOGGING]` section
3. Verify log level settings

## Adding New Configuration Options

1. Add the new option to `.conf.example`
2. Add a getter method in `config_parser.py` if needed
3. Use the configuration in `settings.py`
4. Update this documentation

## Example Configurations

### SQLite Development
```ini
[DATABASE]
ENGINE = sqlite3
NAME = db.sqlite3
```

### PostgreSQL Production
```ini
[DATABASE]
ENGINE = postgresql
NAME = restaurant_prod
USER = restaurant_user
PASSWORD = secure_password
HOST = localhost
PORT = 5432
```

### Minimal Logging
```ini
[LOGGING]
LEVEL = WARNING
FILE_PATH = logs/app.log
MAX_FILE_SIZE = 5
BACKUP_COUNT = 3
```
