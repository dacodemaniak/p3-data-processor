from loguru import logger
import sys

class LoggerSetup:
    """
    LoggerSetup is responsible for configuring the logging system of the application.
    It sets up log formatting, log levels, and log destinations (console, file, etc.).
    """

    def __init__(self, log_level="INFO", log_file:str="logs/preprocessing_pipeline.log"):
        self.log_file = log_file
        self.log_level = log_level
        self._setup_logger()

    def _setup_logger(self):
        logger.remove()  # Remove default logger

        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=self.log_level,
            colorize=True
        )

        # Add file handler
        logger.add(
            self.log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )
        
        logger.info("Loguru logger configured successfully")