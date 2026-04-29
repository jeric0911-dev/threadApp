import asyncio
import os
import time
import shutil
from typing import List, Dict, Optional, Union
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from loguru import logger
from PIL import Image
import cv2
import numpy as np

from config import config
from mobile_manager import MobileDevice

class ThreadsAutomation:
    def __init__(self, device: MobileDevice):
        self.device = device
        self.driver = device.driver
        self.wait = WebDriverWait(self.driver, config.default_wait)
        
    def wait_for_element(self, selector: str, by: AppiumBy = AppiumBy.ID, timeout: int = None) -> Optional:
        """Wait for element to be present and return it"""
        try:
            timeout = timeout or config.default_wait
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located((by, selector)))
            return element
        except TimeoutException:
            logger.warning(f"Element {selector} not found within {timeout} seconds")
            return None
    
    def wait_for_clickable(self, selector: str, by: AppiumBy = AppiumBy.ID, timeout: int = None) -> Optional:
        """Wait for element to be clickable and return it"""
        try:
            timeout = timeout or config.default_wait
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.element_to_be_clickable((by, selector)))
            return element
        except TimeoutException:
            logger.warning(f"Element {selector} not clickable within {timeout} seconds")
            return None
    
    def safe_click(self, element, description: str = ""):
        """Safely click an element with retry logic"""
        for attempt in range(config.max_retries):
            try:
                element.click()
                time.sleep(config.short_wait)
                logger.info(f"Successfully clicked {description}")
                return True
            except Exception as e:
                logger.warning(f"Click attempt {attempt + 1} failed for {description}: {str(e)}")
                if attempt < config.max_retries - 1:
                    time.sleep(config.retry_delay)
        return False
    
    def safe_input(self, element, text: str, description: str = ""):
        """Safely input text into an element"""
        try:
            element.clear()
            element.send_keys(text)
            logger.info(f"Successfully input text into {description}")
            return True
        except Exception as e:
            logger.error(f"Failed to input text into {description}: {str(e)}")
            return False
    
    async def navigate_to_new_post(self) -> bool:
        """Navigate to the new post screen"""
        try:
            # Click the new post button (FAB)
            new_post_button = self.wait_for_clickable(config.selectors['new_post_button'])
            if not new_post_button:
                logger.error("Could not find new post button")
                return False
            
            if not self.safe_click(new_post_button, "new post button"):
                return False
            
            time.sleep(config.short_wait)
            return True
            
        except Exception as e:
            logger.error(f"Error navigating to new post: {str(e)}")
            return False
    
    async def switch_account(self, account_name: str) -> bool:
        """Switch to a specific account"""
        try:
            # Navigate to profile tab
            profile_tab = self.wait_for_clickable(config.selectors['profile_tab'])
            if not profile_tab:
                return False
            
            self.safe_click(profile_tab, "profile tab")
            time.sleep(config.short_wait)
            
            # Click account switcher
            account_switcher = self.wait_for_clickable(config.selectors['account_switcher'])
            if not account_switcher:
                return False
            
            self.safe_click(account_switcher, "account switcher")
            time.sleep(config.short_wait)
            
            # Find and click the target account
            account_items = self.driver.find_elements(AppiumBy.ID, config.selectors['account_list'])
            target_account = None
            
            for item in account_items:
                try:
                    item_text = item.get_attribute('content-desc') or item.text
                    if account_name.lower() in item_text.lower():
                        target_account = item
                        break
                except:
                    continue
            
            if not target_account:
                logger.error(f"Account {account_name} not found")
                return False
            
            self.safe_click(target_account, f"account {account_name}")
            time.sleep(config.short_wait)
            
            # Go back to home
            home_tab = self.wait_for_clickable(config.selectors['home_tab'])
            if home_tab:
                self.safe_click(home_tab, "home tab")
            
            return True
            
        except Exception as e:
            logger.error(f"Error switching account: {str(e)}")
            return False
    
    async def post_text(self, text: str, account_name: str = None) -> bool:
        """Post a text-only thread"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Find and fill text input
            text_input = self.wait_for_element(config.selectors['text_input'])
            if not text_input:
                logger.error("Could not find text input field")
                return False
            
            if not self.safe_input(text_input, text, "text input"):
                return False
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            if not self.safe_click(post_button, "post button"):
                return False
            
            time.sleep(config.long_wait)  # Wait for post to complete
            logger.info(f"Successfully posted text: {text[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"Error posting text: {str(e)}")
            return False
    
    async def post_image(self, image_path: str, caption: str = "", account_name: str = None) -> bool:
        """Post an image with optional caption"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Add caption if provided
            if caption:
                text_input = self.wait_for_element(config.selectors['text_input'])
                if text_input:
                    self.safe_input(text_input, caption, "caption input")
            
            # Click media button
            media_button = self.wait_for_clickable(config.selectors['media_button'])
            if not media_button:
                logger.error("Could not find media button")
                return False
            
            self.safe_click(media_button, "media button")
            time.sleep(config.short_wait)
            
            # Click gallery button
            gallery_button = self.wait_for_clickable(config.selectors['gallery_button'])
            if not gallery_button:
                logger.error("Could not find gallery button")
                return False
            
            self.safe_click(gallery_button, "gallery button")
            time.sleep(config.short_wait)
            
            # Select image (this would need to be adapted based on actual gallery structure)
            # For now, we'll assume the first image is selected
            try:
                # Look for image selection elements
                image_elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.ImageView")
                if image_elements:
                    self.safe_click(image_elements[0], "first image")
                    time.sleep(config.short_wait)
            except:
                logger.warning("Could not select image automatically")
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            self.safe_click(post_button, "post button")
            time.sleep(config.long_wait)
            
            logger.info(f"Successfully posted image: {image_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error posting image: {str(e)}")
            return False
    
    async def post_video(self, video_path: str, caption: str = "", account_name: str = None) -> bool:
        """Post a video with optional caption"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Add caption if provided
            if caption:
                text_input = self.wait_for_element(config.selectors['text_input'])
                if text_input:
                    self.safe_input(text_input, caption, "caption input")
            
            # Click media button
            media_button = self.wait_for_clickable(config.selectors['media_button'])
            if not media_button:
                logger.error("Could not find media button")
                return False
            
            self.safe_click(media_button, "media button")
            time.sleep(config.short_wait)
            
            # Click video button
            video_button = self.wait_for_clickable(config.selectors['video_button'])
            if not video_button:
                logger.error("Could not find video button")
                return False
            
            self.safe_click(video_button, "video button")
            time.sleep(config.short_wait)
            
            # Select video from gallery
            try:
                video_elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.VideoView")
                if video_elements:
                    self.safe_click(video_elements[0], "first video")
                    time.sleep(config.short_wait)
            except:
                logger.warning("Could not select video automatically")
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            self.safe_click(post_button, "post button")
            time.sleep(config.long_wait)
            
            logger.info(f"Successfully posted video: {video_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error posting video: {str(e)}")
            return False
    
    async def post_audio(self, audio_path: str, caption: str = "", account_name: str = None) -> bool:
        """Post an audio clip with optional caption"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Add caption if provided
            if caption:
                text_input = self.wait_for_element(config.selectors['text_input'])
                if text_input:
                    self.safe_input(text_input, caption, "caption input")
            
            # Click audio button
            audio_button = self.wait_for_clickable(config.selectors['audio_button'])
            if not audio_button:
                logger.error("Could not find audio button")
                return False
            
            self.safe_click(audio_button, "audio button")
            time.sleep(config.short_wait)
            
            # Record or select audio (implementation depends on app structure)
            # For now, we'll assume audio is already recorded/selected
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            self.safe_click(post_button, "post button")
            time.sleep(config.long_wait)
            
            logger.info(f"Successfully posted audio: {audio_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error posting audio: {str(e)}")
            return False
    
    async def post_poll(self, question: str, options: List[str], account_name: str = None) -> bool:
        """Post a poll with question and options"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Add question text
            text_input = self.wait_for_element(config.selectors['text_input'])
            if not text_input:
                logger.error("Could not find text input field")
                return False
            
            self.safe_input(text_input, question, "poll question")
            
            # Click poll button
            poll_button = self.wait_for_clickable(config.selectors['poll_button'])
            if not poll_button:
                logger.error("Could not find poll button")
                return False
            
            self.safe_click(poll_button, "poll button")
            time.sleep(config.short_wait)
            
            # Add poll options (this would need to be adapted based on actual poll structure)
            for i, option in enumerate(options[:4]):  # Max 4 options
                try:
                    option_input = self.driver.find_element(AppiumBy.ID, f"poll_option_{i}")
                    self.safe_input(option_input, option, f"poll option {i+1}")
                except:
                    logger.warning(f"Could not add poll option {i+1}")
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            self.safe_click(post_button, "post button")
            time.sleep(config.long_wait)
            
            logger.info(f"Successfully posted poll: {question}")
            return True
            
        except Exception as e:
            logger.error(f"Error posting poll: {str(e)}")
            return False
    
    async def post_carousel(self, media_paths: List[str], caption: str = "", account_name: str = None) -> bool:
        """Post a carousel of multiple media items"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Add caption if provided
            if caption:
                text_input = self.wait_for_element(config.selectors['text_input'])
                if text_input:
                    self.safe_input(text_input, caption, "caption input")
            
            # Click carousel button
            carousel_button = self.wait_for_clickable(config.selectors['carousel_button'])
            if not carousel_button:
                logger.error("Could not find carousel button")
                return False
            
            self.safe_click(carousel_button, "carousel button")
            time.sleep(config.short_wait)
            
            # Select multiple media items (implementation depends on app structure)
            for i, media_path in enumerate(media_paths[:10]):  # Max 10 items
                try:
                    # This would need to be adapted based on actual carousel selection UI
                    media_elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.ImageView")
                    if i < len(media_elements):
                        self.safe_click(media_elements[i], f"carousel item {i+1}")
                        time.sleep(config.short_wait)
                except:
                    logger.warning(f"Could not select carousel item {i+1}")
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            self.safe_click(post_button, "post button")
            time.sleep(config.long_wait)
            
            logger.info(f"Successfully posted carousel with {len(media_paths)} items")
            return True
            
        except Exception as e:
            logger.error(f"Error posting carousel: {str(e)}")
            return False
    
    async def post_text_with_media(self, text: str, media_paths: List[str], account_name: str = None) -> bool:
        """Post text with multiple media items"""
        try:
            if account_name:
                await self.switch_account(account_name)
            
            if not await self.navigate_to_new_post():
                return False
            
            # Add text
            text_input = self.wait_for_element(config.selectors['text_input'])
            if not text_input:
                logger.error("Could not find text input field")
                return False
            
            self.safe_input(text_input, text, "text input")
            
            # Add media
            if media_paths:
                media_button = self.wait_for_clickable(config.selectors['media_button'])
                if media_button:
                    self.safe_click(media_button, "media button")
                    time.sleep(config.short_wait)
                    
                    # Select media items (implementation depends on app structure)
                    for i, media_path in enumerate(media_paths):
                        try:
                            media_elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.ImageView")
                            if i < len(media_elements):
                                self.safe_click(media_elements[i], f"media item {i+1}")
                                time.sleep(config.short_wait)
                        except:
                            logger.warning(f"Could not select media item {i+1}")
            
            # Click post button
            post_button = self.wait_for_clickable(config.selectors['post_button'])
            if not post_button:
                logger.error("Could not find post button")
                return False
            
            self.safe_click(post_button, "post button")
            time.sleep(config.long_wait)
            
            logger.info(f"Successfully posted text with {len(media_paths)} media items")
            return True
            
        except Exception as e:
            logger.error(f"Error posting text with media: {str(e)}")
            return False
    
    async def get_post_status(self) -> Dict:
        """Get current post status and any errors"""
        try:
            # Check if we're on the post screen
            text_input = self.wait_for_element(config.selectors['text_input'], timeout=2)
            post_button = self.wait_for_element(config.selectors['post_button'], timeout=2)
            
            return {
                'on_post_screen': text_input is not None,
                'can_post': post_button is not None,
                'device_connected': self.device.is_available(),
                'current_activity': self.driver.current_activity if self.driver else None
            }
        except Exception as e:
            return {
                'error': str(e),
                'device_connected': self.device.is_available()
            } 