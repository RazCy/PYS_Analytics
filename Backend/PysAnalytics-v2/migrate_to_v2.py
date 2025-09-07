#!/usr/bin/env python3
"""
Migration script to help transition from the old structure to the new v2.0 structure.

This script will:
1. Backup the old files
2. Create the new structure
3. Provide instructions for updating imports and configurations
"""

import os
import shutil
import sys
from datetime import datetime
from pathlib import Path


def create_backup():
    """Create a backup of the old files."""
    backup_dir = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(backup_dir, exist_ok=True)
    
    old_files = [
        'app.py',
        'ai_agent.py',
        'enhanced_ai_agent.py',
        'enhanced_data_analyzer.py',
        'ml_models_updated.py',
        'streamlit_ui.py'
    ]
    
    print(f"Creating backup in {backup_dir}/")
    for file in old_files:
        if os.path.exists(file):
            shutil.copy2(file, backup_dir)
            print(f"  ✓ Backed up {file}")
    
    return backup_dir


def create_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        'src/analytics_api',
        'src/analytics_api/api',
        'src/analytics_api/core',
        'src/analytics_api/models',
        'src/analytics_api/services',
        'src/analytics_api/utils',
        'tests',
        'docs',
        'config',
        'logs'
    ]
    
    print("Creating directory structure...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  ✓ Created {directory}/")


def create_env_file():
    """Create .env file from example if it doesn't exist."""
    env_file = '.env'
    if not os.path.exists(env_file):
        env_content = """# Analytics API Configuration

# API Configuration
API_TITLE=Analytics API
API_VERSION=2.0.0
DEBUG=False
HOST=0.0.0.0
PORT=5000

# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
AI_MODEL=gpt-3.5-turbo

# CORS Configuration
CORS_ORIGINS=["*"]

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/analytics_api.log

# File Upload Configuration
MAX_FILE_SIZE=52428800
ALLOWED_EXTENSIONS=[".csv", ".xlsx", ".xls"]

# ML Model Configuration
MODEL_RETRAIN_THRESHOLD=100
PREDICTION_CONFIDENCE_THRESHOLD=0.7
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print(f"  ✓ Created {env_file}")
    else:
        print(f"  ✓ {env_file} already exists")


def create_gitignore():
    """Create .gitignore file if it doesn't exist."""
    gitignore_file = '.gitignore'
    if not os.path.exists(gitignore_file):
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
venv/
env/
ENV/

# Environment variables
.env
.env.local
.env.production

# Logs
logs/
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Backup files
backup_*/

# Test coverage
htmlcov/
.coverage
.pytest_cache/

# Jupyter Notebook
.ipynb_checkpoints

# Data files (optional - uncomment if you don't want to track data files)
# *.csv
# *.xlsx
# *.xls
"""
        with open(gitignore_file, 'w') as f:
            f.write(gitignore_content)
        print(f"  ✓ Created {gitignore_file}")
    else:
        print(f"  ✓ {gitignore_file} already exists")


def print_migration_instructions():
    """Print instructions for completing the migration."""
    print("\n" + "="*60)
    print("MIGRATION TO ANALYTICS API v2.0 COMPLETED!")
    print("="*60)
    
    print("\n📁 NEW PROJECT STRUCTURE:")
    print("├── src/analytics_api/          # Main package")
    print("│   ├── api/                    # API routes")
    print("│   ├── core/                   # Core functionality")
    print("│   ├── models/                 # Data models")
    print("│   ├── services/               # Business logic")
    print("│   └── utils/                  # Utilities")
    print("├── tests/                      # Test files")
    print("├── docs/                       # Documentation")
    print("├── config/                     # Configuration")
    print("├── main.py                     # New entry point")
    print("└── requirements.txt            # Dependencies")
    
    print("\n🚀 NEXT STEPS:")
    print("1. Install dependencies:")
    print("   pip install -r requirements.txt")
    
    print("\n2. Configure environment variables:")
    print("   - Edit .env file with your settings")
    print("   - Add your OpenAI API key")
    
    print("\n3. Run the new application:")
    print("   python main.py")
    
    print("\n4. Test the API:")
    print("   curl http://localhost:5000/api/health")
    
    print("\n📋 BREAKING CHANGES:")
    print("- Old files are backed up but no longer used")
    print("- Import paths have changed")
    print("- Configuration is now environment-based")
    print("- API structure is more RESTful")
    
    print("\n🔧 UPDATING YOUR CODE:")
    print("If you have custom code that imports the old modules:")
    print("- Update import statements to use new package structure")
    print("- Use the new configuration system")
    print("- Update API calls to use new endpoints")
    
    print("\n📚 DOCUMENTATION:")
    print("- See README.md for complete documentation")
    print("- API endpoints are documented in the README")
    print("- Check tests/ for usage examples")
    
    print("\n🆘 SUPPORT:")
    print("- Check the logs/ directory for application logs")
    print("- Review the backup/ directory for old files")
    print("- See README.md for troubleshooting")


def main():
    """Main migration function."""
    print("🔄 MIGRATING TO ANALYTICS API v2.0")
    print("="*40)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found. Please run this script from the project root.")
        sys.exit(1)
    
    try:
        # Create backup
        backup_dir = create_backup()
        
        # Create new structure
        create_directories()
        
        # Create configuration files
        create_env_file()
        create_gitignore()
        
        # Print instructions
        print_migration_instructions()
        
        print(f"\n✅ Migration completed successfully!")
        print(f"📁 Old files backed up to: {backup_dir}/")
        
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
