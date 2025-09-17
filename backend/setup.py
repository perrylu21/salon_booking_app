"""
Salon Booking System - Backend Setup Script
This script helps set up the backend environment and install dependencies.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed!")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python 3.9 or higher is required!")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible!")
    return True

def install_dependencies():
    """Install Python dependencies."""
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found!")
        return False
    
    return run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing Python dependencies"
    )

def create_env_file():
    """Create .env file from example if it doesn't exist."""
    if not os.path.exists('.env') and os.path.exists('env.example'):
        print("🔄 Creating .env file from example...")
        try:
            with open('env.example', 'r') as src:
                content = src.read()
            with open('.env', 'w') as dst:
                dst.write(content)
            print("✅ .env file created successfully!")
            print("⚠️  Please update the .env file with your actual configuration values.")
            return True
        except Exception as e:
            print(f"❌ Failed to create .env file: {e}")
            return False
    elif os.path.exists('.env'):
        print("✅ .env file already exists!")
        return True
    else:
        print("⚠️  No env.example file found. You may need to create .env manually.")
        return True

def check_database_connection():
    """Check if database connection is configured."""
    print("🔄 Checking database configuration...")
    
    # Try to import and check database URL
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        db_url = os.getenv('DATABASE_URL', '')
        if not db_url:
            print("⚠️  DATABASE_URL not set in .env file")
            print("   Please update .env file with your database connection string")
            return False
        
        if 'postgresql://' in db_url:
            print("✅ PostgreSQL database configured")
        elif 'sqlite://' in db_url:
            print("✅ SQLite database configured")
        else:
            print("⚠️  Unknown database type in DATABASE_URL")
        
        return True
    except ImportError:
        print("❌ python-dotenv not installed")
        return False

def main():
    """Main setup function."""
    print("🚀 Setting up Salon Booking System Backend...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed during dependency installation!")
        print("Please try running: pip install -r requirements.txt")
        sys.exit(1)
    
    # Create .env file
    create_env_file()
    
    # Check database configuration
    check_database_connection()
    
    print("\n" + "=" * 50)
    print("🎉 Backend setup completed!")
    print("\nNext steps:")
    print("1. Update the .env file with your database configuration")
    print("2. Set up your database (PostgreSQL or SQLite)")
    print("3. Run: python app.py")
    print("\nFor more information, see the README.md file.")

if __name__ == '__main__':
    main()
