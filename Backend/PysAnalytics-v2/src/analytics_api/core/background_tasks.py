"""
Background tasks for production maintenance.
"""

import threading
import time
from datetime import datetime, timedelta
from typing import Optional

from .logging import logger
from .session_manager import session_manager


class BackgroundTaskManager:
    """Manages background tasks for production maintenance."""
    
    def __init__(self):
        """Initialize background task manager."""
        self.tasks = {}
        self.running = False
        self.thread: Optional[threading.Thread] = None
    
    def start(self):
        """Start background tasks."""
        if self.running:
            logger.warning("Background tasks already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run_tasks, daemon=True)
        self.thread.start()
        logger.info("Background tasks started")
    
    def stop(self):
        """Stop background tasks."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Background tasks stopped")
    
    def _run_tasks(self):
        """Main task runner loop."""
        while self.running:
            try:
                # Run session cleanup every 30 minutes
                if 'session_cleanup' not in self.tasks or \
                   (datetime.now() - self.tasks['session_cleanup']).seconds > 1800:
                    self._cleanup_sessions()
                    self.tasks['session_cleanup'] = datetime.now()
                
                # Run other maintenance tasks here
                # Example: log rotation, cache cleanup, etc.
                
                # Sleep for 5 minutes before next check
                time.sleep(300)
                
            except Exception as e:
                logger.error(f"Error in background task: {str(e)}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def _cleanup_sessions(self):
        """Clean up expired sessions."""
        try:
            session_manager.cleanup_expired_sessions()
            logger.debug("Session cleanup completed")
        except Exception as e:
            logger.error(f"Session cleanup failed: {str(e)}")
    
    def get_task_status(self) -> dict:
        """Get status of background tasks."""
        return {
            'running': self.running,
            'tasks': self.tasks,
            'last_cleanup': self.tasks.get('session_cleanup'),
            'uptime': datetime.now() - self.tasks.get('start_time', datetime.now())
        }


# Global background task manager
background_task_manager = BackgroundTaskManager()
