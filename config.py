import os
from typing import Dict, List, Optional
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class MobileConfig(BaseModel):
    device_id: str
    platform: str = "Android"
    app_package: str = "com.instagram.threads"
    app_activity: str = "com.instagram.threads.MainActivity"
    automation_name: str = "UiAutomator2"
    no_reset: bool = True
    new_command_timeout: int = 3600
    auto_grant_permissions: bool = True

class ThreadsConfig(BaseModel):
    # Appium server settings
    appium_host: str = "localhost"
    appium_port: int = 4723
    
    # Threads app specific selectors
    selectors: Dict[str, str] = {
        "new_post_button": "com.instagram.threads:id/fab",
        "text_input": "com.instagram.threads:id/thread_text_input",
        "post_button": "com.instagram.threads:id/post_button",
        "media_button": "com.instagram.threads:id/media_button",
        "camera_button": "com.instagram.threads:id/camera_button",
        "gallery_button": "com.instagram.threads:id/gallery_button",
        "poll_button": "com.instagram.threads:id/poll_button",
        "audio_button": "com.instagram.threads:id/audio_button",
        "carousel_button": "com.instagram.threads:id/carousel_button",
        "video_button": "com.instagram.threads:id/video_button",
        "account_switcher": "com.instagram.threads:id/account_switcher",
        "account_list": "com.instagram.threads:id/account_list_item",
        "confirm_button": "com.instagram.threads:id/confirm_button",
        "cancel_button": "com.instagram.threads:id/cancel_button",
        "back_button": "android.widget.ImageButton",
        "home_tab": "com.instagram.threads:id/home_tab",
        "profile_tab": "com.instagram.threads:id/profile_tab"
    }
    
    # Content types
    content_types: List[str] = [
        "text",
        "image", 
        "video",
        "audio",
        "poll",
        "carousel",
        "text_with_media"
    ]
    
    # File paths
    media_folder: str = "media"
    logs_folder: str = "logs"
    temp_folder: str = "temp"
    
    # Timing settings
    default_wait: int = 10
    short_wait: int = 3
    long_wait: int = 30
    
    # Retry settings
    max_retries: int = 3
    retry_delay: int = 5

# Global configuration instance
config = ThreadsConfig()

# Create necessary directories
for folder in [config.media_folder, config.logs_folder, config.temp_folder]:
    os.makedirs(folder, exist_ok=True) 