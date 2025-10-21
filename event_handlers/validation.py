import logging

from typing import (Any)
from pathlib import Path

from validator.validator import ConfigValidator

log = logging.getLogger(__name__)

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class ValidationEventHandler(FileSystemEventHandler):
    """Watchdog event handler to trigger re-validation on file changes."""

    def __init__(self, validator: ConfigValidator, scan_directory: str, output_file: Path):
        self.observer  = Observer()
        self.validator = validator
        self.scan_directory = scan_directory
        self.output_file = output_file
        # Use a debounce mechanism to avoid rapid-fire validations
        self.last_run_time = 0
        self.debounce_period = 1.0  # 1 second

    def on_any_event(self, event: Any) -> None:
        if event.is_directory:
            return
        
        # Check if the file is one we care about
        if any(event.src_path.endswith(ext) for ext in ('.yaml', '.yml')):
            current_time = time.time()
            if current_time - self.last_run_time > self.debounce_period:
                self.last_run_time = current_time
                log.info(f"Change detected: {event.src_path}. Re-validating...")
                
                # Run the validation and print the new report
                report = self.validator.run_validation()
                self.validator.print_summary_and_save(report, self.output_file)

    def schedule(self):
        self.observer.schedule(self, self.scan_directory, recursive=True)
        self.observer.start()

    def kill(self):
        self.observer.stop()
        self.observer.join()