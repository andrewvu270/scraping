"""
Logger - Task 3
Structured logging with JSON formatting
"""
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional


class StructuredLogger:
    """Logger with structured JSON formatting"""
    
    def __init__(self, name: str = "ontario-scraper"):
        """Initialize structured logger
        
        Args:
            name: Logger name
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Remove existing handlers
        self.logger.handlers = []
        
        # Console handler with custom formatter
        handler = logging.StreamHandler()
        handler.setLevel(logging.DEBUG)
        handler.setFormatter(self._get_formatter())
        self.logger.addHandler(handler)
    
    def _get_formatter(self) -> logging.Formatter:
        """Get custom JSON formatter"""
        return logging.Formatter('%(message)s')
    
    def _format_log(self, level: str, category: str, message: str, 
                    context: Optional[Dict[str, Any]] = None) -> str:
        """Format log entry as JSON
        
        Args:
            level: Log level (DEBUG, INFO, WARNING, ERROR)
            category: Log category (scraping, extraction, database, etc.)
            message: Log message
            context: Additional context data
            
        Returns:
            JSON formatted log string
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": level,
            "category": category,
            "message": message
        }
        
        if context:
            log_entry["context"] = context
        
        return json.dumps(log_entry)
    
    def debug(self, category: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log debug message"""
        self.logger.debug(self._format_log("DEBUG", category, message, context))
    
    def info(self, category: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log info message"""
        self.logger.info(self._format_log("INFO", category, message, context))
    
    def warning(self, category: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log warning message"""
        self.logger.warning(self._format_log("WARNING", category, message, context))
    
    def error(self, category: str, message: str, context: Optional[Dict[str, Any]] = None):
        """Log error message"""
        self.logger.error(self._format_log("ERROR", category, message, context))
    
    def log_scrape_start(self, institution_name: str, url: str):
        """Log start of institution scraping"""
        self.info("scraping", f"Starting scrape of {institution_name}", {
            "institution": institution_name,
            "url": url
        })
    
    def log_scrape_complete(self, institution_name: str, programs_found: int):
        """Log completion of institution scraping"""
        self.info("scraping", f"Completed scrape of {institution_name}", {
            "institution": institution_name,
            "programs_found": programs_found
        })
    
    def log_scrape_error(self, institution_name: str, error: str):
        """Log scraping error"""
        self.error("scraping", f"Failed to scrape {institution_name}", {
            "institution": institution_name,
            "error": error
        })
    
    def log_validation_error(self, record_type: str, field: str, value: Any, error: str):
        """Log validation error"""
        self.error("validation", f"Validation failed for {record_type}.{field}", {
            "record_type": record_type,
            "field": field,
            "value": str(value),
            "error": error
        })
    
    def log_database_error(self, operation: str, error: str, data: Optional[Dict[str, Any]] = None):
        """Log database error"""
        context = {"operation": operation, "error": error}
        if data:
            context["data"] = data
        self.error("database", f"Database operation failed: {operation}", context)
    
    def log_summary(self, institutions_processed: int, programs_extracted: int, 
                   records_stored: int, errors_count: int):
        """Log summary statistics"""
        self.info("summary", "Scraping completed", {
            "institutions_processed": institutions_processed,
            "programs_extracted": programs_extracted,
            "records_stored": records_stored,
            "errors_encountered": errors_count
        })
