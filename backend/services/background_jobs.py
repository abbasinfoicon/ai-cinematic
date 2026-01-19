"""
Background Job System - Handles long-running tasks safely
Uses asyncio tasks with proper error handling and progress tracking
"""

import asyncio
from typing import Dict, Optional
from datetime import datetime
from fastapi import BackgroundTasks


class BackgroundJobManager:
    """
    Manages background jobs for long-running tasks.
    Tracks progress, handles errors, and provides status updates.
    """

    def __init__(self):
        self.jobs: Dict[str, Dict] = {}

    def start_job(
        self, job_id: str, job_type: str, background_tasks: BackgroundTasks, 
        task_func, *args, **kwargs
    ) -> str:
        """
        Start a background job.
        
        Args:
            job_id: Unique job ID
            job_type: Type of job (render, generate_scenes, etc.)
            background_tasks: FastAPI BackgroundTasks instance
            task_func: Async function to run
            *args, **kwargs: Arguments for task_func
            
        Returns:
            Job ID
        """
        self.jobs[job_id] = {
            "id": job_id,
            "type": job_type,
            "status": "running",
            "progress": 0,
            "startedAt": datetime.now().isoformat(),
            "error": None
        }
        
        # Add task to FastAPI background tasks
        background_tasks.add_task(self._run_job, job_id, task_func, *args, **kwargs)
        
        return job_id

    async def _run_job(self, job_id: str, task_func, *args, **kwargs):
        """Run job with error handling"""
        try:
            await task_func(*args, **kwargs)
            self.jobs[job_id]["status"] = "completed"
            self.jobs[job_id]["progress"] = 100
            self.jobs[job_id]["completedAt"] = datetime.now().isoformat()
        except Exception as e:
            import traceback
            error_msg = str(e)
            traceback.print_exc()
            self.jobs[job_id]["status"] = "failed"
            self.jobs[job_id]["error"] = error_msg
            self.jobs[job_id]["failedAt"] = datetime.now().isoformat()

    def update_progress(self, job_id: str, progress: int, status_message: Optional[str] = None):
        """Update job progress"""
        if job_id in self.jobs:
            self.jobs[job_id]["progress"] = progress
            if status_message:
                self.jobs[job_id]["statusMessage"] = status_message

    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """Get job status"""
        return self.jobs.get(job_id)

    def get_all_jobs(self) -> Dict[str, Dict]:
        """Get all jobs"""
        return self.jobs


# Global job manager instance
job_manager = BackgroundJobManager()
