import asyncio
import json
import os
from typing import Dict, List, Optional, Set
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from loguru import logger
import time

from config import MobileConfig, config

class MobileDevice:
    def __init__(self, device_id: str, device_name: str = None):
        self.device_id = device_id
        self.device_name = device_name or device_id
        self.driver: Optional[webdriver.Remote] = None
        self.accounts: List[str] = []
        self.is_connected = False
        self.last_activity = time.time()
        
    def get_capabilities(self) -> Dict:
        """Get Appium capabilities for this device"""
        return {
            'platformName': 'Android',
            'deviceName': self.device_id,
            'automationName': 'UiAutomator2',
            'appPackage': config.selectors.get('app_package', 'com.instagram.threads'),
            'appActivity': config.selectors.get('app_activity', 'com.instagram.threads.MainActivity'),
            'noReset': True,
            'newCommandTimeout': 3600,
            'autoGrantPermissions': True,
            'udid': self.device_id
        }
    
    async def connect(self) -> bool:
        """Connect to the mobile device via Appium"""
        try:
            appium_url = f"http://{config.appium_host}:{config.appium_port}/wd/hub"
            self.driver = webdriver.Remote(appium_url, self.get_capabilities())
            self.is_connected = True
            self.last_activity = time.time()
            logger.info(f"Successfully connected to device: {self.device_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to device {self.device_name}: {str(e)}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from the mobile device"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
        self.driver = None
        self.is_connected = False
        logger.info(f"Disconnected from device: {self.device_name}")
    
    def is_available(self) -> bool:
        """Check if device is available for tasks"""
        return self.is_connected and self.driver is not None
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = time.time()

class MobileManager:
    def __init__(self):
        self.devices: Dict[str, MobileDevice] = {}
        self.connected_devices: Set[str] = set()
        self.device_status_file = "device_status.json"
        self.load_device_status()
    
    def load_device_status(self):
        """Load device status from file"""
        try:
            if os.path.exists(self.device_status_file):
                with open(self.device_status_file, 'r') as f:
                    data = json.load(f)
                    for device_id, device_data in data.items():
                        device = MobileDevice(device_id, device_data.get('name'))
                        device.accounts = device_data.get('accounts', [])
                        self.devices[device_id] = device
        except Exception as e:
            logger.error(f"Error loading device status: {str(e)}")
    
    def save_device_status(self):
        """Save device status to file"""
        try:
            data = {}
            for device_id, device in self.devices.items():
                data[device_id] = {
                    'name': device.device_name,
                    'accounts': device.accounts,
                    'is_connected': device.is_connected
                }
            with open(self.device_status_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving device status: {str(e)}")
    
    async def add_device(self, device_id: str, device_name: str = None) -> bool:
        """Add a new device to the manager"""
        if device_id in self.devices:
            logger.warning(f"Device {device_id} already exists")
            return False
        
        device = MobileDevice(device_id, device_name)
        self.devices[device_id] = device
        
        # Try to connect
        if await device.connect():
            self.connected_devices.add(device_id)
            await self.detect_accounts(device)
        
        self.save_device_status()
        return True
    
    async def remove_device(self, device_id: str) -> bool:
        """Remove a device from the manager"""
        if device_id not in self.devices:
            return False
        
        device = self.devices[device_id]
        device.disconnect()
        
        if device_id in self.connected_devices:
            self.connected_devices.remove(device_id)
        
        del self.devices[device_id]
        self.save_device_status()
        logger.info(f"Removed device: {device_id}")
        return True
    
    async def connect_device(self, device_id: str) -> bool:
        """Connect to a specific device"""
        if device_id not in self.devices:
            logger.error(f"Device {device_id} not found")
            return False
        
        device = self.devices[device_id]
        if await device.connect():
            self.connected_devices.add(device_id)
            await self.detect_accounts(device)
            self.save_device_status()
            return True
        return False
    
    async def disconnect_device(self, device_id: str) -> bool:
        """Disconnect a specific device"""
        if device_id not in self.devices:
            return False
        
        device = self.devices[device_id]
        device.disconnect()
        
        if device_id in self.connected_devices:
            self.connected_devices.remove(device_id)
        
        self.save_device_status()
        return True
    
    async def detect_accounts(self, device: MobileDevice) -> List[str]:
        """Detect accounts on the device"""
        try:
            if not device.is_available():
                return []
            
            # Navigate to profile tab
            profile_tab = device.driver.find_element(AppiumBy.ID, config.selectors['profile_tab'])
            profile_tab.click()
            time.sleep(config.short_wait)
            
            # Look for account switcher
            try:
                account_switcher = device.driver.find_element(AppiumBy.ID, config.selectors['account_switcher'])
                account_switcher.click()
                time.sleep(config.short_wait)
                
                # Get all account items
                account_items = device.driver.find_elements(AppiumBy.ID, config.selectors['account_list'])
                accounts = []
                
                for item in account_items:
                    try:
                        account_name = item.get_attribute('content-desc') or item.text
                        if account_name:
                            accounts.append(account_name)
                    except:
                        continue
                
                device.accounts = accounts
                logger.info(f"Detected {len(accounts)} accounts on device {device.device_name}")
                
                # Go back to home
                back_button = device.driver.find_element(AppiumBy.CLASS_NAME, config.selectors['back_button'])
                back_button.click()
                time.sleep(config.short_wait)
                
                home_tab = device.driver.find_element(AppiumBy.ID, config.selectors['home_tab'])
                home_tab.click()
                
            except Exception as e:
                logger.warning(f"Could not detect accounts on {device.device_name}: {str(e)}")
                device.accounts = ["default_account"]
            
            return device.accounts
            
        except Exception as e:
            logger.error(f"Error detecting accounts on {device.device_name}: {str(e)}")
            device.accounts = ["default_account"]
            return device.accounts
    
    def get_available_device(self) -> Optional[MobileDevice]:
        """Get an available device for tasks"""
        for device_id in self.connected_devices:
            device = self.devices[device_id]
            if device.is_available():
                return device
        return None
    
    def get_device_by_id(self, device_id: str) -> Optional[MobileDevice]:
        """Get device by ID"""
        return self.devices.get(device_id)
    
    def get_all_devices(self) -> List[MobileDevice]:
        """Get all devices"""
        return list(self.devices.values())
    
    def get_connected_devices(self) -> List[MobileDevice]:
        """Get all connected devices"""
        return [self.devices[device_id] for device_id in self.connected_devices 
                if device_id in self.devices]
    
    def get_device_status(self) -> Dict:
        """Get status of all devices"""
        status = {}
        for device_id, device in self.devices.items():
            status[device_id] = {
                'name': device.device_name,
                'connected': device.is_connected,
                'accounts': device.accounts,
                'last_activity': device.last_activity
            }
        return status
    
    async def health_check(self):
        """Perform health check on all connected devices"""
        disconnected_devices = []
        
        for device_id in self.connected_devices:
            device = self.devices[device_id]
            try:
                # Try to get device info to check if still connected
                device.driver.current_activity
                device.update_activity()
            except:
                logger.warning(f"Device {device.device_name} appears to be disconnected")
                disconnected_devices.append(device_id)
        
        # Remove disconnected devices
        for device_id in disconnected_devices:
            await self.disconnect_device(device_id)
        
        return len(disconnected_devices) == 0
    
    async def cleanup(self):
        """Cleanup all connections"""
        for device in self.devices.values():
            device.disconnect()
        self.connected_devices.clear()
        self.save_device_status()
        logger.info("Cleaned up all device connections")

# Global mobile manager instance
mobile_manager = MobileManager() 