"""
Django management command to delete migration files while preserving __init__.py files.

This command will:
1. Find all migrations folders in the project
2. Delete all .py files except __init__.py
3. Delete all __pycache__ folders and their contents
4. Provide a summary of what was deleted

Usage:
    python manage.py delete_migrations [--dry-run] [--confirm]
    
Options:
    --dry-run    Show what would be deleted without actually deleting
    --confirm    Skip confirmation prompt and delete immediately
"""

import os
import shutil
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings


class Command(BaseCommand):
    help = 'Delete migration files while preserving __init__.py files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Skip confirmation prompt and delete immediately',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        confirm = options['confirm']
        
        # Find all migrations folders
        migrations_folders = self.find_migrations_folders()
        
        if not migrations_folders:
            self.stdout.write(
                self.style.WARNING('No migrations folders found.')
            )
            return
        
        # Collect files to delete
        files_to_delete = []
        folders_to_delete = []
        
        for folder in migrations_folders:
            folder_path = Path(folder)
            self.stdout.write(f'Scanning: {folder_path}')
            
            # Find Python files (excluding __init__.py)
            for py_file in folder_path.glob('*.py'):
                if py_file.name != '__init__.py':
                    files_to_delete.append(py_file)
            
            # Find __pycache__ folders
            for pycache_folder in folder_path.glob('__pycache__'):
                folders_to_delete.append(pycache_folder)
        
        if not files_to_delete and not folders_to_delete:
            self.stdout.write(
                self.style.SUCCESS('No migration files found to delete.')
            )
            return
        
        # Display what will be deleted
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.WARNING('FILES TO BE DELETED:'))
        self.stdout.write('='*60)
        
        if files_to_delete:
            self.stdout.write(f'\nPython files ({len(files_to_delete)}):')
            for file_path in files_to_delete:
                self.stdout.write(f'  - {file_path}')
        
        if folders_to_delete:
            self.stdout.write(f'\n__pycache__ folders ({len(folders_to_delete)}):')
            for folder_path in folders_to_delete:
                self.stdout.write(f'  - {folder_path}')
        
        self.stdout.write('='*60)
        
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS('\nDRY RUN: No files were actually deleted.')
            )
            return
        
        # Confirmation prompt
        if not confirm:
            self.stdout.write(
                self.style.WARNING('\nWARNING: This will permanently delete the above files!')
            )
            response = input('\nAre you sure you want to continue? (yes/no): ')
            if response.lower() not in ['yes', 'y']:
                self.stdout.write(
                    self.style.WARNING('Operation cancelled.')
                )
                return
        
        # Delete files and folders
        deleted_files = 0
        deleted_folders = 0
        
        try:
            # Delete Python files
            for file_path in files_to_delete:
                try:
                    file_path.unlink()
                    deleted_files += 1
                    self.stdout.write(f'Deleted: {file_path}')
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error deleting {file_path}: {e}')
                    )
            
            # Delete __pycache__ folders
            for folder_path in folders_to_delete:
                try:
                    shutil.rmtree(folder_path)
                    deleted_folders += 1
                    self.stdout.write(f'Deleted: {folder_path}')
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error deleting {folder_path}: {e}')
                    )
            
            # Summary
            self.stdout.write('\n' + '='*60)
            self.stdout.write(self.style.SUCCESS('DELETION SUMMARY:'))
            self.stdout.write('='*60)
            self.stdout.write(f'Python files deleted: {deleted_files}')
            self.stdout.write(f'__pycache__ folders deleted: {deleted_folders}')
            self.stdout.write(f'Total items deleted: {deleted_files + deleted_folders}')
            self.stdout.write('='*60)
            
            if deleted_files > 0 or deleted_folders > 0:
                self.stdout.write(
                    self.style.SUCCESS('\nMigration cleanup completed successfully!')
                )
                self.stdout.write(
                    self.style.WARNING(
                        'Note: You may need to run "python manage.py makemigrations" '
                        'to recreate migrations if needed.'
                    )
                )
            
        except Exception as e:
            raise CommandError(f'Error during deletion: {e}')

    def find_migrations_folders(self):
        """Find all migrations folders in the project."""
        migrations_folders = []
        base_dir = Path(settings.BASE_DIR)
        
        # Look for migrations folders in all Django apps
        for app in settings.INSTALLED_APPS:
            if not app.startswith('django.'):
                # Try to find the app directory
                app_path = base_dir / app
                if app_path.exists():
                    migrations_path = app_path / 'migrations'
                    if migrations_path.exists() and migrations_path.is_dir():
                        migrations_folders.append(str(migrations_path))
        
        # Also check for any migrations folders in the project root
        for migrations_path in base_dir.rglob('migrations'):
            if migrations_path.is_dir() and str(migrations_path) not in migrations_folders:
                # Only include migrations folders that are not in virtual environments
                if 'venv' not in str(migrations_path) and 'site-packages' not in str(migrations_path):
                    migrations_folders.append(str(migrations_path))
        
        return migrations_folders
