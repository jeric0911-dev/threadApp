#!/usr/bin/env python3
"""
Threads Mobile Automation System
A scalable console-based application for automating Threads app publications across multiple mobile devices.
"""

import asyncio
import json
import os
import sys
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)
logger.add(
    "logs/threads_automation.log",
    rotation="1 day",
    retention="7 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG"
)

from config import config
from mobile_manager import mobile_manager
from task_scheduler import task_scheduler

class ThreadsAutomationCLI:
    def __init__(self):
        self.running = False
        self.commands = {
            'help': self.show_help,
            'devices': self.list_devices,
            'add_device': self.add_device,
            'remove_device': self.remove_device,
            'connect_device': self.connect_device,
            'disconnect_device': self.disconnect_device,
            'accounts': self.list_accounts,
            'post_text': self.post_text,
            'post_image': self.post_image,
            'post_video': self.post_video,
            'post_audio': self.post_audio,
            'post_poll': self.post_poll,
            'post_carousel': self.post_carousel,
            'post_text_media': self.post_text_media,
            'tasks': self.list_tasks,
            'task_status': self.task_status,
            'cancel_task': self.cancel_task,
            'clear_tasks': self.clear_tasks,
            'stats': self.show_stats,
            'start_scheduler': self.start_scheduler,
            'stop_scheduler': self.stop_scheduler,
            'quit': self.quit_app,
            'exit': self.quit_app
        }
    
    def show_help(self):
        """Show available commands"""
        print("\n" + "="*60)
        print("THREADS MOBILE AUTOMATION SYSTEM - COMMANDS")
        print("="*60)
        print("Device Management:")
        print("  devices                    - List all devices")
        print("  add_device <device_id>     - Add a new device")
        print("  remove_device <device_id>  - Remove a device")
        print("  connect_device <device_id> - Connect to a device")
        print("  disconnect_device <device_id> - Disconnect a device")
        print("  accounts                   - List accounts on devices")
        print()
        print("Posting Commands:")
        print("  post_text <text> [device_id] [account] - Post text")
        print("  post_image <path> [caption] [device_id] [account] - Post image")
        print("  post_video <path> [caption] [device_id] [account] - Post video")
        print("  post_audio <path> [caption] [device_id] [account] - Post audio")
        print("  post_poll <question> <option1,option2,...> [device_id] [account] - Post poll")
        print("  post_carousel <path1,path2,...> [caption] [device_id] [account] - Post carousel")
        print("  post_text_media <text> <path1,path2,...> [device_id] [account] - Post text with media")
        print()
        print("Task Management:")
        print("  tasks                      - List all tasks")
        print("  task_status <task_id>      - Get task status")
        print("  cancel_task <task_id>      - Cancel a task")
        print("  clear_tasks                - Clear completed tasks")
        print("  stats                      - Show statistics")
        print()
        print("System Control:")
        print("  start_scheduler            - Start task scheduler")
        print("  stop_scheduler             - Stop task scheduler")
        print("  help                       - Show this help")
        print("  quit/exit                  - Exit application")
        print("="*60)
    
    async def list_devices(self):
        """List all devices and their status"""
        devices = mobile_manager.get_all_devices()
        if not devices:
            print("No devices registered.")
            return
        
        print("\n" + "="*80)
        print("DEVICE STATUS")
        print("="*80)
        print(f"{'Device ID':<20} {'Name':<20} {'Status':<12} {'Accounts':<20} {'Last Activity':<20}")
        print("-"*80)
        
        for device in devices:
            status = "Connected" if device.is_connected else "Disconnected"
            accounts_str = ", ".join(device.accounts[:2]) + ("..." if len(device.accounts) > 2 else "")
            last_activity = datetime.fromtimestamp(device.last_activity).strftime("%Y-%m-%d %H:%M:%S")
            
            print(f"{device.device_id:<20} {device.device_name:<20} {status:<12} {accounts_str:<20} {last_activity:<20}")
        
        print("="*80)
    
    async def add_device(self, device_id: str, device_name: str = None):
        """Add a new device"""
        if not device_id:
            print("Error: Device ID is required")
            return
        
        success = await mobile_manager.add_device(device_id, device_name)
        if success:
            print(f"Device {device_id} added successfully")
        else:
            print(f"Failed to add device {device_id}")
    
    async def remove_device(self, device_id: str):
        """Remove a device"""
        if not device_id:
            print("Error: Device ID is required")
            return
        
        success = await mobile_manager.remove_device(device_id)
        if success:
            print(f"Device {device_id} removed successfully")
        else:
            print(f"Failed to remove device {device_id}")
    
    async def connect_device(self, device_id: str):
        """Connect to a device"""
        if not device_id:
            print("Error: Device ID is required")
            return
        
        success = await mobile_manager.connect_device(device_id)
        if success:
            print(f"Device {device_id} connected successfully")
        else:
            print(f"Failed to connect device {device_id}")
    
    async def disconnect_device(self, device_id: str):
        """Disconnect a device"""
        if not device_id:
            print("Error: Device ID is required")
            return
        
        success = await mobile_manager.disconnect_device(device_id)
        if success:
            print(f"Device {device_id} disconnected successfully")
        else:
            print(f"Failed to disconnect device {device_id}")
    
    async def list_accounts(self):
        """List accounts on all devices"""
        devices = mobile_manager.get_connected_devices()
        if not devices:
            print("No connected devices.")
            return
        
        print("\n" + "="*60)
        print("ACCOUNTS ON DEVICES")
        print("="*60)
        
        for device in devices:
            print(f"\nDevice: {device.device_name} ({device.device_id})")
            if device.accounts:
                for i, account in enumerate(device.accounts, 1):
                    print(f"  {i}. {account}")
            else:
                print("  No accounts detected")
        
        print("="*60)
    
    async def post_text(self, text: str, device_id: str = None, account_name: str = None):
        """Post text content"""
        if not text:
            print("Error: Text content is required")
            return
        
        task_id = await task_scheduler.add_text_post(text, device_id, account_name)
        print(f"Text post task created: {task_id}")
    
    async def post_image(self, image_path: str, caption: str = "", device_id: str = None, account_name: str = None):
        """Post image content"""
        if not image_path:
            print("Error: Image path is required")
            return
        
        if not os.path.exists(image_path):
            print(f"Error: Image file not found: {image_path}")
            return
        
        task_id = await task_scheduler.add_image_post(image_path, caption, device_id, account_name)
        print(f"Image post task created: {task_id}")
    
    async def post_video(self, video_path: str, caption: str = "", device_id: str = None, account_name: str = None):
        """Post video content"""
        if not video_path:
            print("Error: Video path is required")
            return
        
        if not os.path.exists(video_path):
            print(f"Error: Video file not found: {video_path}")
            return
        
        task_id = await task_scheduler.add_video_post(video_path, caption, device_id, account_name)
        print(f"Video post task created: {task_id}")
    
    async def post_audio(self, audio_path: str, caption: str = "", device_id: str = None, account_name: str = None):
        """Post audio content"""
        if not audio_path:
            print("Error: Audio path is required")
            return
        
        if not os.path.exists(audio_path):
            print(f"Error: Audio file not found: {audio_path}")
            return
        
        task_id = await task_scheduler.add_audio_post(audio_path, caption, device_id, account_name)
        print(f"Audio post task created: {task_id}")
    
    async def post_poll(self, question: str, options_str: str, device_id: str = None, account_name: str = None):
        """Post poll content"""
        if not question or not options_str:
            print("Error: Question and options are required")
            return
        
        options = [opt.strip() for opt in options_str.split(',')]
        if len(options) < 2:
            print("Error: At least 2 options are required")
            return
        
        task_id = await task_scheduler.add_poll_post(question, options, device_id, account_name)
        print(f"Poll post task created: {task_id}")
    
    async def post_carousel(self, media_paths_str: str, caption: str = "", device_id: str = None, account_name: str = None):
        """Post carousel content"""
        if not media_paths_str:
            print("Error: Media paths are required")
            return
        
        media_paths = [path.strip() for path in media_paths_str.split(',')]
        for path in media_paths:
            if not os.path.exists(path):
                print(f"Error: Media file not found: {path}")
                return
        
        task_id = await task_scheduler.add_carousel_post(media_paths, caption, device_id, account_name)
        print(f"Carousel post task created: {task_id}")
    
    async def post_text_media(self, text: str, media_paths_str: str, device_id: str = None, account_name: str = None):
        """Post text with media content"""
        if not text or not media_paths_str:
            print("Error: Text and media paths are required")
            return
        
        media_paths = [path.strip() for path in media_paths_str.split(',')]
        for path in media_paths:
            if not os.path.exists(path):
                print(f"Error: Media file not found: {path}")
                return
        
        task_id = await task_scheduler.add_text_with_media_post(text, media_paths, device_id, account_name)
        print(f"Text with media post task created: {task_id}")
    
    async def list_tasks(self):
        """List all tasks"""
        tasks = task_scheduler.get_all_tasks()
        if not tasks:
            print("No tasks found.")
            return
        
        print("\n" + "="*100)
        print("TASK LIST")
        print("="*100)
        print(f"{'Task ID':<15} {'Type':<12} {'Status':<10} {'Device':<15} {'Account':<15} {'Created':<20} {'Completed':<20}")
        print("-"*100)
        
        for task in tasks:
            created = datetime.fromisoformat(task['created_at']).strftime("%Y-%m-%d %H:%M:%S")
            completed = datetime.fromisoformat(task['completed_at']).strftime("%Y-%m-%d %H:%M:%S") if task['completed_at'] else "-"
            
            print(f"{task['task_id']:<15} {task['content_type']:<12} {task['status']:<10} "
                  f"{task['device_id'] or '-':<15} {task['account_name'] or '-':<15} "
                  f"{created:<20} {completed:<20}")
        
        print("="*100)
    
    async def task_status(self, task_id: str):
        """Get status of a specific task"""
        if not task_id:
            print("Error: Task ID is required")
            return
        
        task = task_scheduler.get_task_status(task_id)
        if not task:
            print(f"Task {task_id} not found")
            return
        
        print(f"\nTask Status: {task_id}")
        print(f"Type: {task['content_type']}")
        print(f"Status: {task['status']}")
        print(f"Device: {task['device_id'] or 'Auto'}")
        print(f"Account: {task['account_name'] or 'Default'}")
        print(f"Created: {task['created_at']}")
        if task['completed_at']:
            print(f"Completed: {task['completed_at']}")
        if task['error_message']:
            print(f"Error: {task['error_message']}")
    
    async def cancel_task(self, task_id: str):
        """Cancel a task"""
        if not task_id:
            print("Error: Task ID is required")
            return
        
        success = await task_scheduler.cancel_task(task_id)
        if success:
            print(f"Task {task_id} cancelled successfully")
        else:
            print(f"Failed to cancel task {task_id}")
    
    async def clear_tasks(self):
        """Clear completed tasks"""
        await task_scheduler.clear_completed_tasks()
        print("Completed tasks cleared")
    
    def show_stats(self):
        """Show system statistics"""
        stats = task_scheduler.get_stats()
        device_stats = mobile_manager.get_device_status()
        
        print("\n" + "="*60)
        print("SYSTEM STATISTICS")
        print("="*60)
        print(f"Total Tasks: {stats['total_tasks']}")
        print(f"Pending Tasks: {stats['pending_tasks']}")
        print(f"Running Tasks: {stats['running_tasks']}")
        print(f"Completed Tasks: {stats['completed_tasks']}")
        print(f"Failed Tasks: {stats['failed_tasks']}")
        print()
        print(f"Total Devices: {len(device_stats)}")
        print(f"Connected Devices: {len([d for d in device_stats.values() if d['connected']])}")
        print("="*60)
    
    async def start_scheduler(self):
        """Start the task scheduler"""
        if task_scheduler.is_running:
            print("Task scheduler is already running")
            return
        
        print("Starting task scheduler...")
        asyncio.create_task(task_scheduler.start())
        print("Task scheduler started")
    
    async def stop_scheduler(self):
        """Stop the task scheduler"""
        if not task_scheduler.is_running:
            print("Task scheduler is not running")
            return
        
        print("Stopping task scheduler...")
        task_scheduler.is_running = False
        print("Task scheduler stopped")
    
    async def quit_app(self):
        """Quit the application"""
        print("Shutting down...")
        self.running = False
        
        # Stop scheduler
        if task_scheduler.is_running:
            task_scheduler.is_running = False
        
        # Cleanup devices
        await mobile_manager.cleanup()
        
        print("Goodbye!")
        sys.exit(0)
    
    async def process_command(self, command: str):
        """Process a command"""
        parts = command.strip().split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        if cmd in self.commands:
            try:
                if cmd in ['post_text', 'post_image', 'post_video', 'post_audio', 'post_poll', 'post_carousel', 'post_text_media']:
                    # Handle posting commands with variable arguments
                    await self.commands[cmd](*args)
                elif cmd in ['add_device', 'remove_device', 'connect_device', 'disconnect_device']:
                    # Handle device commands
                    if len(args) >= 1:
                        await self.commands[cmd](*args)
                    else:
                        print(f"Error: {cmd} requires a device ID")
                elif cmd in ['task_status', 'cancel_task']:
                    # Handle task commands
                    if len(args) >= 1:
                        await self.commands[cmd](*args)
                    else:
                        print(f"Error: {cmd} requires a task ID")
                else:
                    # Handle simple commands
                    await self.commands[cmd]()
            except Exception as e:
                print(f"Error executing command '{cmd}': {str(e)}")
        else:
            print(f"Unknown command: {cmd}")
            print("Type 'help' for available commands")
    
    async def run(self):
        """Run the CLI application"""
        print("="*60)
        print("THREADS MOBILE AUTOMATION SYSTEM")
        print("="*60)
        print("Type 'help' for available commands")
        print("Type 'quit' or 'exit' to exit")
        print("="*60)
        
        self.running = True
        
        # Start scheduler automatically
        await self.start_scheduler()
        
        while self.running:
            try:
                command = input("\n> ")
                if command.strip():
                    await self.process_command(command)
            except KeyboardInterrupt:
                print("\nUse 'quit' or 'exit' to exit the application")
            except EOFError:
                break
            except Exception as e:
                print(f"Error: {str(e)}")

async def main():
    """Main entry point"""
    cli = ThreadsAutomationCLI()
    await cli.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nApplication interrupted")
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        sys.exit(1) 