# Threads Mobile Automation System

A scalable, console-based mobile automation system for automating Threads app publications across multiple Android devices. This system can handle unlimited mobile devices and automatically detects accounts on each device.

## Features

- **Multi-Device Support**: Connect and manage unlimited Android devices
- **Account Detection**: Automatically detects all accounts on each mobile device
- **Content Types**: Supports all Threads publication types:
  - Text posts
  - Image posts with captions
  - Video posts with captions
  - Audio posts with captions
  - Polls with multiple options
  - Carousels with multiple media items
  - Text posts with media attachments
- **Task Scheduling**: Queue and schedule posts for later execution
- **Scalable Architecture**: Handle multiple devices simultaneously
- **Error Handling**: Robust error handling with retry mechanisms
- **Console Interface**: Simple command-line interface for easy management
- **Persistent Storage**: Tasks and device status are saved to disk

## Prerequisites

### System Requirements
- Python 3.8 or higher
- Windows 10/11 (for Android automation)
- ADB (Android Debug Bridge) installed and configured
- Appium Server running

### Android Device Setup
1. Enable Developer Options on your Android device
2. Enable USB Debugging
3. Connect device via USB
4. Install Threads app from Google Play Store
5. Log in to your Threads accounts

### Appium Setup
1. Install Node.js (https://nodejs.org/)
2. Install Appium globally:
   ```bash
   npm install -g appium
   ```
3. Install Appium Doctor to check setup:
   ```bash
   npm install -g appium-doctor
   appium-doctor --android
   ```
4. Start Appium server:
   ```bash
   appium
   ```

## Installation

1. Clone or download this repository
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### Device IDs
To find your device ID, run:
```bash
adb devices
```

### Appium Configuration
The system is configured to connect to Appium at `localhost:4723` by default. You can modify this in `config.py` if needed.

### Threads App Selectors
The system includes predefined selectors for Threads app elements. These may need to be updated if the app interface changes. You can modify selectors in `config.py`.

## Usage

### Starting the System
```bash
python main.py
```

### Basic Commands

#### Device Management
```bash
# List all devices
devices

# Add a new device
add_device <device_id>

# Connect to a device
connect_device <device_id>

# List accounts on devices
accounts
```

#### Posting Content
```bash
# Post text
post_text "Hello, this is a test post!"

# Post image with caption
post_image "path/to/image.jpg" "Check out this amazing photo!"

# Post video
post_video "path/to/video.mp4" "Amazing video content!"

# Post poll
post_poll "What's your favorite color?" "Red,Blue,Green,Yellow"

# Post carousel
post_carousel "image1.jpg,image2.jpg,image3.jpg" "Multiple images!"

# Post text with media
post_text_media "Check out these photos!" "photo1.jpg,photo2.jpg"
```

#### Task Management
```bash
# List all tasks
tasks

# Check task status
task_status <task_id>

# Cancel a task
cancel_task <task_id>

# Show statistics
stats
```

#### System Control
```bash
# Start scheduler
start_scheduler

# Stop scheduler
stop_scheduler

# Show help
help

# Exit application
quit
```

## Advanced Usage

### Scheduling Posts
You can schedule posts for later execution by modifying the task scheduler. The system supports:
- Immediate posting
- Scheduled posting (future implementation)
- Batch posting
- Priority-based posting

### Multi-Account Management
The system automatically detects all accounts on each device. You can:
- Switch between accounts on the same device
- Post to specific accounts
- Manage multiple accounts across multiple devices

### Error Handling
The system includes comprehensive error handling:
- Automatic retry for failed tasks
- Device connection monitoring
- Task failure logging
- Graceful error recovery

## File Structure

```
threadApp/
├── main.py                 # Main application entry point
├── config.py              # Configuration settings
├── mobile_manager.py      # Device management
├── threads_automation.py  # Threads app automation
├── task_scheduler.py      # Task scheduling and execution
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── media/                # Media files directory
├── logs/                 # Log files directory
├── temp/                 # Temporary files directory
├── device_status.json    # Device status persistence
└── tasks.json           # Task persistence
```

## Troubleshooting

### Common Issues

1. **Device Not Detected**
   - Ensure USB debugging is enabled
   - Check ADB connection: `adb devices`
   - Restart ADB server: `adb kill-server && adb start-server`

2. **Appium Connection Failed**
   - Verify Appium server is running
   - Check Appium server logs
   - Ensure correct port configuration

3. **Threads App Not Found**
   - Verify Threads app is installed
   - Check app package name in config
   - Ensure app is logged in

4. **Element Not Found**
   - Update selectors in config.py
   - Check if app interface has changed
   - Verify app is in correct state

### Debug Mode
Enable debug logging by modifying the log level in `main.py`:
```python
logger.add(sys.stdout, level="DEBUG")
```

## Security Considerations

- Keep device IDs and account information secure
- Don't share device_status.json or tasks.json files
- Use secure connections when possible
- Regularly update dependencies

## Performance Optimization

- Limit concurrent tasks per device
- Use appropriate wait times between actions
- Monitor device performance
- Clean up completed tasks regularly

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and personal use only. Please respect Threads' terms of service and use responsibly.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs in the `logs/` directory
3. Ensure all prerequisites are met
4. Verify device and app setup

## Changelog

### Version 1.0.0
- Initial release
- Multi-device support
- All content type support
- Task scheduling
- Console interface
- Persistent storage 