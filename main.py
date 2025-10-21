import argparse
import logging
import sys
import time

from pathlib import Path
from typing import (Any, Dict, List, Optional, Protocol, Tuple, Callable, Set, DefaultDict)

from validator.validator import ConfigValidator
from event_handlers.validation import ValidationEventHandler
from tests.unit import run_unit_tests

log = logging.getLogger(__name__)

def setup_logging(level: int = logging.INFO) -> None:
    """Configures basic logging."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    # Silence watchdog's noisy logging unless in debug
    if level > logging.DEBUG:
        logging.getLogger("watchdog").setLevel(logging.WARNING)

def main() -> None:
    """Main entry point for the script."""
    
    parser = argparse.ArgumentParser(
        description="Concurrent Configuration Deployment Validator.",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "directory",
        nargs="?",  # Optional, so --test can be run without it
        default=".",
        help="Directory to scan for config files (default: current directory)."
    )
    parser.add_argument(
        "-o", "--output",
        default="validation_report.json",
        help="Path to save the JSON report (default: validation_report.json)."
    )
    parser.add_argument(
        "-w", "--watch",
        action="store_true",
        help="Enable watch mode to re-validate on file changes."
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run built-in unit tests."
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable debug logging."
    )
    
    args = parser.parse_args()

    # Setup logging level
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(log_level)

    if args.test:
        log.info("Running unit tests...")
        run_unit_tests()

    # Proceed with validation
    scan_directory = Path(args.directory).resolve()
    output_file = Path(args.output).resolve()
    
    if not scan_directory.is_dir():
        log.error(f"Error: Directory not found: {scan_directory}")
        sys.exit(1)
        
    validator = ConfigValidator(scan_directory)

    # Initial run
    log.info("Performing initial validation run...")
    report = validator.run_validation()
    validator.print_summary_and_save(report, output_file)
    
    if args.watch:
        log.info(f"Entering watch mode. Monitoring {scan_directory} for changes...")
        event_handler = ValidationEventHandler(validator, str(scan_directory), output_file)
        event_handler.schedule()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            log.info("Watch mode stopped by user.")
            event_handler.kill()

if __name__ == "__main__":
    main()
