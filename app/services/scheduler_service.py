"""
Scheduler Service for the Weekly Newsletter System.
Manages automatic newsletter generation on a weekly schedule.
"""

from datetime import datetime
from typing import Optional, Callable
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.services.config_service import ConfigurationService
from app.utils.logger import get_logger


logger = get_logger(__name__)


class SchedulerService:
    """Service for scheduling automatic newsletter generation."""
    
    def __init__(self, generation_callback: Optional[Callable] = None):
        """
        Initialize the scheduler service.
        
        Args:
            generation_callback: Callback function to execute when generation is triggered.
                               Should be a callable that takes no arguments.
        """
        self.scheduler = BackgroundScheduler()
        self.config_service = ConfigurationService()
        self.generation_callback = generation_callback
        self._job_id = 'weekly_newsletter_generation'
    
    def start(self) -> None:
        """
        Start the scheduler background thread.
        
        This method initializes the APScheduler and loads any configured schedule
        from the database. If a schedule is configured and enabled, it will be
        added to the scheduler.
        """
        logger.info("Starting scheduler service")
        
        # Start the scheduler
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Scheduler background thread started")
        
        # Load and apply any existing schedule from database
        schedule = self.config_service.get_schedule()
        if schedule and schedule['enabled']:
            day_of_week = schedule['day_of_week']
            hour = schedule['hour']
            minute = schedule['minute']
            
            if day_of_week is not None and hour is not None and minute is not None:
                self.update_schedule(day_of_week, hour, minute)
                logger.info(f"Loaded schedule from database: day={day_of_week}, "
                          f"hour={hour}, minute={minute}")
    
    def update_schedule(self, day_of_week: int, hour: int, minute: int) -> None:
        """
        Configure weekly generation time.
        
        Updates the scheduler to trigger newsletter generation at the specified
        day and time each week. Removes any existing scheduled job before adding
        the new one.
        
        Args:
            day_of_week: Day of week (0=Monday, 1=Tuesday, ..., 6=Sunday)
            hour: Hour in 24-hour format (0-23)
            minute: Minute (0-59)
        """
        logger.info(f"Updating schedule: day_of_week={day_of_week}, hour={hour}, minute={minute}")
        
        # Remove existing job if it exists
        if self.scheduler.get_job(self._job_id):
            self.scheduler.remove_job(self._job_id)
            logger.info(f"Removed existing scheduled job: {self._job_id}")
        
        # Create cron trigger for weekly execution
        # APScheduler uses 0=Monday, 6=Sunday which matches our convention
        trigger = CronTrigger(
            day_of_week=day_of_week,
            hour=hour,
            minute=minute
        )
        
        # Add the job to the scheduler
        self.scheduler.add_job(
            func=self._scheduled_generation_wrapper,
            trigger=trigger,
            id=self._job_id,
            name='Weekly Newsletter Generation',
            replace_existing=True
        )
        
        logger.info(f"Scheduled job added: {self._job_id} - "
                   f"Will run weekly on day {day_of_week} at {hour:02d}:{minute:02d}")
    
    def trigger_generation(self) -> None:
        """
        Manually trigger newsletter generation.
        
        This method immediately executes the generation callback without waiting
        for the scheduled time. It logs the manual trigger event.
        """
        logger.info("Manual newsletter generation triggered")
        
        if self.generation_callback:
            try:
                self.generation_callback()
                logger.info("Manual generation completed")
            except Exception as e:
                logger.error(f"Error during manual generation: {str(e)}", exc_info=True)
        else:
            logger.warning("No generation callback configured, cannot trigger generation")
    
    def _scheduled_generation_wrapper(self) -> None:
        """
        Wrapper for scheduled generation that adds logging.
        
        This method is called by the scheduler at the configured time.
        It logs the execution status and timestamp for automatic generations.
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"Scheduled newsletter generation triggered at {timestamp}")
        
        if self.generation_callback:
            try:
                self.generation_callback()
                logger.info(f"Scheduled generation completed successfully at {timestamp}")
            except Exception as e:
                error_msg = f"Error during scheduled generation: {str(e)}"
                logger.error(error_msg, exc_info=True)
        else:
            logger.error("No generation callback configured, cannot execute scheduled generation")
    
    def shutdown(self) -> None:
        """
        Shutdown the scheduler gracefully.
        
        This method should be called when the application is shutting down
        to ensure all scheduled jobs are properly terminated.
        """
        if self.scheduler.running:
            logger.info("Shutting down scheduler")
            self.scheduler.shutdown(wait=True)
            logger.info("Scheduler shutdown complete")
