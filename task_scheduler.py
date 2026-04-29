import asyncio
import json
import time
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from loguru import logger
import schedule
import os

from config import config
from mobile_manager import mobile_manager
from threads_automation import ThreadsAutomation

@dataclass
class PostTask:
    task_id: str
    content_type: str
    content: Dict[str, Any]
    device_id: Optional[str] = None
    account_name: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    priority: int = 1
    retry_count: int = 0
    max_retries: int = 3
    status: str = "pending"  # pending, running, completed, failed
    created_at: datetime = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PostTask':
        # Convert string timestamps back to datetime objects
        if 'scheduled_time' in data and data['scheduled_time']:
            data['scheduled_time'] = datetime.fromisoformat(data['scheduled_time'])
        if 'created_at' in data and data['created_at']:
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'completed_at' in data and data['completed_at']:
            data['completed_at'] = datetime.fromisoformat(data['completed_at'])
        
        return cls(**data)

class TaskScheduler:
    def __init__(self):
        self.tasks: Dict[str, PostTask] = {}
        self.running_tasks: Dict[str, PostTask] = {}
        self.completed_tasks: List[PostTask] = []
        self.failed_tasks: List[PostTask] = []
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.is_running = False
        self.task_file = "tasks.json"
        self.load_tasks()
        
        # Statistics
        self.stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'pending_tasks': 0,
            'running_tasks': 0
        }
    
    def load_tasks(self):
        """Load tasks from file"""
        try:
            if os.path.exists(self.task_file):
                with open(self.task_file, 'r') as f:
                    data = json.load(f)
                    for task_data in data.get('tasks', []):
                        task = PostTask.from_dict(task_data)
                        self.tasks[task.task_id] = task
                    
                    # Update statistics
                    self.update_stats()
                    logger.info(f"Loaded {len(self.tasks)} tasks from file")
        except Exception as e:
            logger.error(f"Error loading tasks: {str(e)}")
    
    def save_tasks(self):
        """Save tasks to file"""
        try:
            data = {
                'tasks': [task.to_dict() for task in self.tasks.values()],
                'stats': self.stats,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.task_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving tasks: {str(e)}")
    
    def update_stats(self):
        """Update task statistics"""
        self.stats['total_tasks'] = len(self.tasks)
        self.stats['pending_tasks'] = len([t for t in self.tasks.values() if t.status == "pending"])
        self.stats['running_tasks'] = len([t for t in self.tasks.values() if t.status == "running"])
        self.stats['completed_tasks'] = len(self.completed_tasks)
        self.stats['failed_tasks'] = len(self.failed_tasks)
    
    def generate_task_id(self) -> str:
        """Generate unique task ID"""
        return f"task_{int(time.time())}_{random.randint(1000, 9999)}"
    
    async def add_task(self, content_type: str, content: Dict[str, Any], 
                      device_id: str = None, account_name: str = None,
                      scheduled_time: datetime = None, priority: int = 1) -> str:
        """Add a new task to the scheduler"""
        task_id = self.generate_task_id()
        
        task = PostTask(
            task_id=task_id,
            content_type=content_type,
            content=content,
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time,
            priority=priority
        )
        
        self.tasks[task_id] = task
        self.update_stats()
        self.save_tasks()
        
        # Add to queue if not scheduled for future
        if not scheduled_time or scheduled_time <= datetime.now():
            await self.task_queue.put(task)
        
        logger.info(f"Added task {task_id}: {content_type}")
        return task_id
    
    async def add_text_post(self, text: str, device_id: str = None, 
                           account_name: str = None, scheduled_time: datetime = None) -> str:
        """Add a text post task"""
        return await self.add_task(
            content_type="text",
            content={"text": text},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def add_image_post(self, image_path: str, caption: str = "", 
                            device_id: str = None, account_name: str = None,
                            scheduled_time: datetime = None) -> str:
        """Add an image post task"""
        return await self.add_task(
            content_type="image",
            content={"image_path": image_path, "caption": caption},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def add_video_post(self, video_path: str, caption: str = "",
                            device_id: str = None, account_name: str = None,
                            scheduled_time: datetime = None) -> str:
        """Add a video post task"""
        return await self.add_task(
            content_type="video",
            content={"video_path": video_path, "caption": caption},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def add_audio_post(self, audio_path: str, caption: str = "",
                            device_id: str = None, account_name: str = None,
                            scheduled_time: datetime = None) -> str:
        """Add an audio post task"""
        return await self.add_task(
            content_type="audio",
            content={"audio_path": audio_path, "caption": caption},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def add_poll_post(self, question: str, options: List[str],
                           device_id: str = None, account_name: str = None,
                           scheduled_time: datetime = None) -> str:
        """Add a poll post task"""
        return await self.add_task(
            content_type="poll",
            content={"question": question, "options": options},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def add_carousel_post(self, media_paths: List[str], caption: str = "",
                               device_id: str = None, account_name: str = None,
                               scheduled_time: datetime = None) -> str:
        """Add a carousel post task"""
        return await self.add_task(
            content_type="carousel",
            content={"media_paths": media_paths, "caption": caption},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def add_text_with_media_post(self, text: str, media_paths: List[str],
                                      device_id: str = None, account_name: str = None,
                                      scheduled_time: datetime = None) -> str:
        """Add a text with media post task"""
        return await self.add_task(
            content_type="text_with_media",
            content={"text": text, "media_paths": media_paths},
            device_id=device_id,
            account_name=account_name,
            scheduled_time=scheduled_time
        )
    
    async def execute_task(self, task: PostTask) -> bool:
        """Execute a single task"""
        try:
            task.status = "running"
            task.retry_count += 1
            self.running_tasks[task.task_id] = task
            self.update_stats()
            
            # Get device
            device = None
            if task.device_id:
                device = mobile_manager.get_device_by_id(task.device_id)
            else:
                device = mobile_manager.get_available_device()
            
            if not device:
                raise Exception("No available device found")
            
            # Create automation instance
            automation = ThreadsAutomation(device)
            
            # Execute based on content type
            success = False
            
            if task.content_type == "text":
                success = await automation.post_text(
                    task.content["text"], 
                    task.account_name
                )
            
            elif task.content_type == "image":
                success = await automation.post_image(
                    task.content["image_path"],
                    task.content.get("caption", ""),
                    task.account_name
                )
            
            elif task.content_type == "video":
                success = await automation.post_video(
                    task.content["video_path"],
                    task.content.get("caption", ""),
                    task.account_name
                )
            
            elif task.content_type == "audio":
                success = await automation.post_audio(
                    task.content["audio_path"],
                    task.content.get("caption", ""),
                    task.account_name
                )
            
            elif task.content_type == "poll":
                success = await automation.post_poll(
                    task.content["question"],
                    task.content["options"],
                    task.account_name
                )
            
            elif task.content_type == "carousel":
                success = await automation.post_carousel(
                    task.content["media_paths"],
                    task.content.get("caption", ""),
                    task.account_name
                )
            
            elif task.content_type == "text_with_media":
                success = await automation.post_text_with_media(
                    task.content["text"],
                    task.content["media_paths"],
                    task.account_name
                )
            
            # Update task status
            if success:
                task.status = "completed"
                task.completed_at = datetime.now()
                self.completed_tasks.append(task)
                logger.info(f"Task {task.task_id} completed successfully")
            else:
                raise Exception("Task execution failed")
            
            return success
            
        except Exception as e:
            task.status = "failed"
            task.error_message = str(e)
            task.completed_at = datetime.now()
            
            if task.retry_count < task.max_retries:
                # Re-queue for retry
                task.status = "pending"
                await self.task_queue.put(task)
                logger.warning(f"Task {task.task_id} failed, will retry ({task.retry_count}/{task.max_retries})")
            else:
                self.failed_tasks.append(task)
                logger.error(f"Task {task.task_id} failed permanently: {str(e)}")
            
            return False
        
        finally:
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
            self.update_stats()
            self.save_tasks()
    
    async def task_worker(self):
        """Worker that processes tasks from the queue"""
        while self.is_running:
            try:
                # Get task from queue with timeout
                task = await asyncio.wait_for(self.task_queue.get(), timeout=1.0)
                
                # Check if task is scheduled for future
                if task.scheduled_time and task.scheduled_time > datetime.now():
                    # Re-queue for later
                    await self.task_queue.put(task)
                    continue
                
                # Execute task
                await self.execute_task(task)
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error in task worker: {str(e)}")
    
    async def start(self):
        """Start the task scheduler"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start worker tasks
        worker_tasks = []
        for _ in range(3):  # Start 3 worker tasks
            worker_tasks.append(asyncio.create_task(self.task_worker()))
        
        # Start health check task
        health_task = asyncio.create_task(self.health_check_loop())
        
        logger.info("Task scheduler started")
        
        try:
            # Keep running
            while self.is_running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down task scheduler...")
        finally:
            self.is_running = False
            
            # Cancel all tasks
            for task in worker_tasks:
                task.cancel()
            
            health_task.cancel()
            
            # Wait for tasks to complete
            await asyncio.gather(*worker_tasks, return_exceptions=True)
            await asyncio.gather(health_task, return_exceptions=True)
            
            logger.info("Task scheduler stopped")
    
    async def health_check_loop(self):
        """Periodic health check loop"""
        while self.is_running:
            try:
                await mobile_manager.health_check()
                await asyncio.sleep(30)  # Check every 30 seconds
            except Exception as e:
                logger.error(f"Health check error: {str(e)}")
                await asyncio.sleep(60)  # Wait longer on error
    
    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get status of a specific task"""
        task = self.tasks.get(task_id)
        if task:
            return task.to_dict()
        return None
    
    def get_all_tasks(self) -> List[Dict]:
        """Get all tasks"""
        return [task.to_dict() for task in self.tasks.values()]
    
    def get_pending_tasks(self) -> List[Dict]:
        """Get pending tasks"""
        return [task.to_dict() for task in self.tasks.values() if task.status == "pending"]
    
    def get_running_tasks(self) -> List[Dict]:
        """Get running tasks"""
        return [task.to_dict() for task in self.tasks.values() if task.status == "running"]
    
    def get_completed_tasks(self) -> List[Dict]:
        """Get completed tasks"""
        return [task.to_dict() for task in self.completed_tasks]
    
    def get_failed_tasks(self) -> List[Dict]:
        """Get failed tasks"""
        return [task.to_dict() for task in self.failed_tasks]
    
    def get_stats(self) -> Dict:
        """Get scheduler statistics"""
        return self.stats.copy()
    
    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a pending task"""
        task = self.tasks.get(task_id)
        if task and task.status == "pending":
            task.status = "cancelled"
            self.update_stats()
            self.save_tasks()
            logger.info(f"Cancelled task {task_id}")
            return True
        return False
    
    async def clear_completed_tasks(self):
        """Clear completed and failed tasks"""
        self.completed_tasks.clear()
        self.failed_tasks.clear()
        self.update_stats()
        self.save_tasks()
        logger.info("Cleared completed and failed tasks")

# Global task scheduler instance
task_scheduler = TaskScheduler() 