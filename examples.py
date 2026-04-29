#!/usr/bin/env python3
"""
Examples and sample usage for Threads Mobile Automation System
"""

import asyncio
import os
from datetime import datetime, timedelta
from mobile_manager import mobile_manager
from task_scheduler import task_scheduler

async def example_basic_setup():
    """Example: Basic setup and device connection"""
    print("=== Basic Setup Example ===")
    
    # Add a device (replace with your actual device ID)
    device_id = "your_device_id_here"
    success = await mobile_manager.add_device(device_id, "My Android Device")
    
    if success:
        print(f"✅ Device {device_id} added successfully")
        
        # List all devices
        devices = mobile_manager.get_all_devices()
        print(f"📱 Total devices: {len(devices)}")
        
        # Check device status
        device = mobile_manager.get_device_by_id(device_id)
        if device and device.is_connected:
            print(f"✅ Device {device_id} is connected")
            print(f"📧 Accounts detected: {len(device.accounts)}")
        else:
            print(f"❌ Device {device_id} is not connected")
    else:
        print(f"❌ Failed to add device {device_id}")

async def example_text_posting():
    """Example: Posting text content"""
    print("\n=== Text Posting Example ===")
    
    # Post simple text
    task_id1 = await task_scheduler.add_text_post(
        "Hello Threads! This is an automated post from our system! 🚀",
        device_id="your_device_id_here"
    )
    print(f"📝 Text post task created: {task_id1}")
    
    # Post text with specific account
    task_id2 = await task_scheduler.add_text_post(
        "Another automated post from a different account! 📱",
        device_id="your_device_id_here",
        account_name="your_account_name"
    )
    print(f"📝 Text post task created: {task_id2}")

async def example_media_posting():
    """Example: Posting media content"""
    print("\n=== Media Posting Example ===")
    
    # Post image with caption
    image_path = "media/sample_image.jpg"
    if os.path.exists(image_path):
        task_id = await task_scheduler.add_image_post(
            image_path,
            "Check out this amazing photo! 📸 #automation #threads",
            device_id="your_device_id_here"
        )
        print(f"🖼️ Image post task created: {task_id}")
    else:
        print(f"⚠️ Image file not found: {image_path}")
    
    # Post video with caption
    video_path = "media/sample_video.mp4"
    if os.path.exists(video_path):
        task_id = await task_scheduler.add_video_post(
            video_path,
            "Amazing video content! 🎥 #video #content",
            device_id="your_device_id_here"
        )
        print(f"🎥 Video post task created: {task_id}")
    else:
        print(f"⚠️ Video file not found: {video_path}")

async def example_poll_posting():
    """Example: Posting polls"""
    print("\n=== Poll Posting Example ===")
    
    # Create a poll
    question = "What's your favorite programming language?"
    options = ["Python", "JavaScript", "Java", "C++"]
    
    task_id = await task_scheduler.add_poll_post(
        question,
        options,
        device_id="your_device_id_here"
    )
    print(f"📊 Poll post task created: {task_id}")

async def example_carousel_posting():
    """Example: Posting carousels"""
    print("\n=== Carousel Posting Example ===")
    
    # Create a carousel with multiple images
    media_paths = [
        "media/image1.jpg",
        "media/image2.jpg", 
        "media/image3.jpg"
    ]
    
    # Check if files exist
    existing_files = [path for path in media_paths if os.path.exists(path)]
    
    if existing_files:
        task_id = await task_scheduler.add_carousel_post(
            existing_files,
            "Multiple amazing photos! 📸 #carousel #photos",
            device_id="your_device_id_here"
        )
        print(f"🖼️ Carousel post task created: {task_id}")
    else:
        print("⚠️ No media files found for carousel")

async def example_text_with_media():
    """Example: Posting text with media attachments"""
    print("\n=== Text with Media Example ===")
    
    text = "Check out these amazing photos from our latest project! 🚀"
    media_paths = ["media/photo1.jpg", "media/photo2.jpg"]
    
    # Check if files exist
    existing_files = [path for path in media_paths if os.path.exists(path)]
    
    if existing_files:
        task_id = await task_scheduler.add_text_with_media_post(
            text,
            existing_files,
            device_id="your_device_id_here"
        )
        print(f"📝 Text with media task created: {task_id}")
    else:
        print("⚠️ No media files found")

async def example_batch_posting():
    """Example: Batch posting multiple content types"""
    print("\n=== Batch Posting Example ===")
    
    device_id = "your_device_id_here"
    task_ids = []
    
    # Create multiple posts
    posts = [
        ("text", "First post of the day! ☀️"),
        ("text", "Second post with some thoughts 💭"),
        ("text", "Third post about automation 🤖"),
    ]
    
    for post_type, content in posts:
        if post_type == "text":
            task_id = await task_scheduler.add_text_post(content, device_id)
            task_ids.append(task_id)
            print(f"📝 Created text post task: {task_id}")
    
    print(f"✅ Created {len(task_ids)} batch posts")

async def example_task_monitoring():
    """Example: Monitoring task status"""
    print("\n=== Task Monitoring Example ===")
    
    # Get all tasks
    all_tasks = task_scheduler.get_all_tasks()
    print(f"📋 Total tasks: {len(all_tasks)}")
    
    # Get pending tasks
    pending_tasks = task_scheduler.get_pending_tasks()
    print(f"⏳ Pending tasks: {len(pending_tasks)}")
    
    # Get running tasks
    running_tasks = task_scheduler.get_running_tasks()
    print(f"🔄 Running tasks: {len(running_tasks)}")
    
    # Get completed tasks
    completed_tasks = task_scheduler.get_completed_tasks()
    print(f"✅ Completed tasks: {len(completed_tasks)}")
    
    # Get failed tasks
    failed_tasks = task_scheduler.get_failed_tasks()
    print(f"❌ Failed tasks: {len(failed_tasks)}")
    
    # Show statistics
    stats = task_scheduler.get_stats()
    print(f"\n📊 Statistics: {stats}")

async def example_device_management():
    """Example: Managing multiple devices"""
    print("\n=== Device Management Example ===")
    
    # Add multiple devices
    devices = [
        ("device_001", "Samsung Galaxy S21"),
        ("device_002", "Google Pixel 6"),
        ("device_003", "OnePlus 9"),
    ]
    
    for device_id, device_name in devices:
        success = await mobile_manager.add_device(device_id, device_name)
        if success:
            print(f"✅ Added device: {device_name} ({device_id})")
        else:
            print(f"❌ Failed to add device: {device_name} ({device_id})")
    
    # List all devices
    all_devices = mobile_manager.get_all_devices()
    print(f"\n📱 Total devices registered: {len(all_devices)}")
    
    # Show connected devices
    connected_devices = mobile_manager.get_connected_devices()
    print(f"🔗 Connected devices: {len(connected_devices)}")
    
    # Show device status
    device_status = mobile_manager.get_device_status()
    for device_id, status in device_status.items():
        print(f"  {device_id}: {status['name']} - {'🟢 Connected' if status['connected'] else '🔴 Disconnected'}")

async def example_error_handling():
    """Example: Error handling and recovery"""
    print("\n=== Error Handling Example ===")
    
    # Try to post to non-existent device
    try:
        task_id = await task_scheduler.add_text_post(
            "This should fail",
            device_id="non_existent_device"
        )
        print(f"Task created: {task_id}")
    except Exception as e:
        print(f"Expected error: {e}")
    
    # Try to post non-existent file
    try:
        task_id = await task_scheduler.add_image_post(
            "non_existent_file.jpg",
            "This should also fail"
        )
        print(f"Task created: {task_id}")
    except Exception as e:
        print(f"Expected error: {e}")
    
    # Check failed tasks
    failed_tasks = task_scheduler.get_failed_tasks()
    print(f"❌ Failed tasks: {len(failed_tasks)}")

async def example_scheduled_posting():
    """Example: Scheduled posting (future implementation)"""
    print("\n=== Scheduled Posting Example ===")
    
    # Schedule a post for 5 minutes from now
    future_time = datetime.now() + timedelta(minutes=5)
    
    task_id = await task_scheduler.add_text_post(
        "This is a scheduled post! ⏰",
        device_id="your_device_id_here",
        scheduled_time=future_time
    )
    print(f"⏰ Scheduled post task created: {task_id}")
    print(f"📅 Scheduled for: {future_time}")

async def run_all_examples():
    """Run all examples"""
    print("🚀 THREADS MOBILE AUTOMATION - EXAMPLES")
    print("="*60)
    
    try:
        await example_basic_setup()
        await example_text_posting()
        await example_media_posting()
        await example_poll_posting()
        await example_carousel_posting()
        await example_text_with_media()
        await example_batch_posting()
        await example_task_monitoring()
        await example_device_management()
        await example_error_handling()
        await example_scheduled_posting()
        
        print("\n" + "="*60)
        print("✅ All examples completed!")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")

if __name__ == "__main__":
    # Run examples
    asyncio.run(run_all_examples()) 