#!/usr/bin/env python3
"""
Setup script for Threads Mobile Automation System
"""

import os
import sys
import subprocess
from setuptools import setup, find_packages

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)

def install_dependencies():
    """Install required dependencies"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = ["media", "logs", "temp"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

def check_appium():
    """Check if Appium is installed"""
    try:
        result = subprocess.run(["appium", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Appium version: {result.stdout.strip()}")
            return True
        else:
            print("Appium not found. Please install Appium:")
            print("npm install -g appium")
            return False
    except FileNotFoundError:
        print("Appium not found. Please install Appium:")
        print("npm install -g appium")
        return False

def check_adb():
    """Check if ADB is available"""
    try:
        result = subprocess.run(["adb", "version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"ADB version: {result.stdout.split()[4]}")
            return True
        else:
            print("ADB not found. Please install Android SDK Platform Tools")
            return False
    except FileNotFoundError:
        print("ADB not found. Please install Android SDK Platform Tools")
        return False

def main():
    """Main setup function"""
    print("="*60)
    print("THREADS MOBILE AUTOMATION SYSTEM - SETUP")
    print("="*60)
    
    # Check Python version
    print("Checking Python version...")
    check_python_version()
    print(f"Python {sys.version} - OK")
    
    # Install dependencies
    print("\nInstalling Python dependencies...")
    install_dependencies()
    
    # Create directories
    print("\nCreating directories...")
    create_directories()
    
    # Check external dependencies
    print("\nChecking external dependencies...")
    appium_ok = check_appium()
    adb_ok = check_adb()
    
    print("\n" + "="*60)
    print("SETUP COMPLETE")
    print("="*60)
    
    if appium_ok and adb_ok:
        print("✅ All dependencies are ready!")
        print("\nNext steps:")
        print("1. Start Appium server: appium")
        print("2. Connect your Android device via USB")
        print("3. Enable USB debugging on your device")
        print("4. Run: python main.py")
    else:
        print("⚠️  Some dependencies are missing:")
        if not appium_ok:
            print("  - Install Appium: npm install -g appium")
        if not adb_ok:
            print("  - Install Android SDK Platform Tools")
        print("\nPlease install missing dependencies and run setup again")
    
    print("="*60)

if __name__ == "__main__":
    main() 