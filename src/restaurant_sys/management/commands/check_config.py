"""
Django management command to check configuration settings.
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from config import config


class Command(BaseCommand):
    help = 'Check configuration settings and display current values'

    def add_arguments(self, parser):
        parser.add_argument(
            '--section',
            type=str,
            help='Show configuration for a specific section',
        )
        parser.add_argument(
            '--validate',
            action='store_true',
            help='Validate configuration settings',
        )

    def handle(self, *args, **options):
        """Handle the command execution."""
        if options['validate']:
            self.validate_configuration()
        elif options['section']:
            self.show_section(options['section'])
        else:
            self.show_all_configuration()

    def show_all_configuration(self):
        """Display all configuration sections."""
        self.stdout.write(
            self.style.SUCCESS('🍽️  Restaurant Management System Configuration')
        )
        self.stdout.write('=' * 60)
        
        sections = [
            'ENVIRONMENT', 'DATABASE', 'LOGGING',
            'EMAIL', 'SECURITY', 'DEVELOPMENT'
        ]
        
        for section in sections:
            self.show_section(section)
            self.stdout.write('')

    def show_section(self, section_name):
        """Display configuration for a specific section."""
        self.stdout.write(
            self.style.WARNING(f'\n📋 [{section_name}] Section:')
        )
        self.stdout.write('-' * 40)
        
        try:
            if section_name == 'ENVIRONMENT':
                env_config = config.get_environment_config()
                for key, value in env_config.items():
                    if key == 'SECRET_KEY':
                        # Mask secret key for security
                        masked_key = value[:8] + '...' + value[-8:] if len(value) > 16 else '***'
                        self.stdout.write(f'  {key}: {masked_key}')
                    else:
                        self.stdout.write(f'  {key}: {value}')
            
            elif section_name == 'DATABASE':
                db_config = config.get_database_config()
                for key, value in db_config.items():
                    if key == 'PASSWORD':
                        self.stdout.write(f'  {key}: {"***" if value else "Not set"}')
                    else:
                        self.stdout.write(f'  {key}: {value}')
            
            elif section_name == 'LOGGING':
                logging_config = config.get_logging_config()
                self.stdout.write(f'  Level: {logging_config["loggers"]["django"]["level"]}')
                self.stdout.write(f'  File: {logging_config["handlers"]["file"]["filename"]}')
                self.stdout.write(f'  Max Size: {logging_config["handlers"]["file"]["maxBytes"]} bytes')
                self.stdout.write(f'  Backup Count: {logging_config["handlers"]["file"]["backupCount"]}')
            
            elif section_name == 'DEVELOPMENT':
                dev_config = config.get_development_config()
                for key, value in dev_config.items():
                    self.stdout.write(f'  {key}: {value}')
            
            else:
                # Generic section display
                if config.config.has_section(section_name):
                    for key, value in config.config.items(section_name):
                        if 'password' in key.lower() or 'secret' in key.lower():
                            self.stdout.write(f'  {key}: {"***" if value else "Not set"}')
                        else:
                            self.stdout.write(f'  {key}: {value}')
                else:
                    self.stdout.write(f'  Section "{section_name}" not found')
        
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'  Error reading section: {e}')
            )

    def validate_configuration(self):
        """Validate configuration settings."""
        self.stdout.write(
            self.style.SUCCESS('🔍 Validating Configuration...')
        )
        self.stdout.write('=' * 40)
        
        errors = []
        warnings = []
        
        # Check required settings
        try:
            secret_key = config.get('ENVIRONMENT', 'SECRET_KEY', '')
            if not secret_key or secret_key == 'your-secret-key-here':
                errors.append('SECRET_KEY is not set or using default value')
            
            debug = config.get_boolean('ENVIRONMENT', 'DEBUG', None)
            if debug is None:
                errors.append('DEBUG setting is not properly configured')
            
            db_name = config.get('DATABASE', 'NAME', '')
            if not db_name:
                errors.append('Database NAME is not set')
            
            db_engine = config.get('DATABASE', 'ENGINE', '')
            if not db_engine:
                errors.append('Database ENGINE is not set')
            
            # Check if using default password
            db_password = config.get('DATABASE', 'PASSWORD', '')
            if db_password == 'your_password_here':
                warnings.append('Database PASSWORD is using default value')
            
        except Exception as e:
            errors.append(f'Configuration file error: {e}')
        
        # Display results
        if errors:
            self.stdout.write(
                self.style.ERROR(f'\n❌ Found {len(errors)} error(s):')
            )
            for error in errors:
                self.stdout.write(f'  • {error}')
        
        if warnings:
            self.stdout.write(
                self.style.WARNING(f'\n⚠️  Found {len(warnings)} warning(s):')
            )
            for warning in warnings:
                self.stdout.write(f'  • {warning}')
        
        if not errors and not warnings:
            self.stdout.write(
                self.style.SUCCESS('\n✅ Configuration is valid!')
            )
        elif not errors:
            self.stdout.write(
                self.style.SUCCESS('\n✅ Configuration is valid (with warnings)')
            )
        else:
            self.stdout.write(
                self.style.ERROR('\n❌ Configuration has errors that need to be fixed')
            )
