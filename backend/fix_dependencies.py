#!/usr/bin/env python3
"""
Quick fix script for common dependency issues
"""

import subprocess
import sys
import os

def install_flask_cors():
    """Install Flask-CORS specifically."""
    print("🔄 Installing Flask-CORS...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "Flask-CORS==4.0.0"], check=True)
        print("✅ Flask-CORS installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Flask-CORS: {e}")
        return False

def install_all_dependencies():
    """Install all dependencies from requirements.txt."""
    print("🔄 Installing all dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ All dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def main():
    """Main function."""
    print("🔧 Salon Booking System - Dependency Fix")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("requirements.txt"):
        print("❌ requirements.txt not found!")
        print("Please run this script from the backend directory.")
        sys.exit(1)
    
    # Try to install Flask-CORS first
    if install_flask_cors():
        print("\n✅ Flask-CORS issue fixed!")
        print("You can now run: python3 app.py")
    else:
        print("\n🔄 Trying to install all dependencies...")
        if install_all_dependencies():
            print("\n✅ All dependencies installed!")
            print("You can now run: python3 app.py")
        else:
            print("\n❌ Installation failed!")
            print("Please try running manually:")
            print("pip install -r requirements.txt")

if __name__ == "__main__":
    main()
