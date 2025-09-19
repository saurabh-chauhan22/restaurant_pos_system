#!/usr/bin/env python3
"""
Configuration setup script for restaurant management system.
This script helps developers set up their .conf file with appropriate settings.
"""

import os
import shutil
import secrets
from pathlib import Path


def generate_secret_key():
    """Generate a secure Django secret key."""
    return secrets.token_urlsafe(50)


def setup_configuration():
    """Set up the configuration file for the developer."""
    config_example = Path(__file__).parent / '.conf.example'
    config_file = Path(__file__).parent / '.conf'
    
    print("🍽️  Restaurant Management System - Configuration Setup")
    print("=" * 60)
    
    # Check if .conf already exists
    if config_file.exists():
        response = input(f"\n⚠️  .conf file already exists. Overwrite? (y/N): ").strip().lower()
        if response != 'y':
            print("❌ Configuration setup cancelled.")
            return
    
    # Copy .conf.example to .conf
    try:
        shutil.copy2(config_example, config_file)
        print(f"✅ Created .conf file from .conf.example")
    except FileNotFoundError:
        print(f"❌ Error: .conf.example file not found!")
        return
    except Exception as e:
        print(f"❌ Error copying configuration file: {e}")
        return
    
    # Generate and update secret key
    secret_key = generate_secret_key()
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = content.replace('your-secret-key-here', secret_key)
        
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Generated new secret key")
    except Exception as e:
        print(f"⚠️  Warning: Could not update secret key: {e}")
    
    # Create logs directory
    logs_dir = Path(__file__).parent / 'logs'
    logs_dir.mkdir(exist_ok=True)
    print(f"✅ Created logs directory")
    
    # Display next steps
    print("\n📋 Next Steps:")
    print("1. Edit the .conf file with your database credentials")
    print("2. Update other settings as needed for your environment")
    print("3. Run: python manage.py migrate")
    print("4. Run: python manage.py runserver")
    
    print(f"\n📁 Configuration file location: {config_file}")
    print(f"📁 Logs directory: {logs_dir}")
    
    print("\n✨ Configuration setup complete!")


if __name__ == "__main__":
    setup_configuration()
