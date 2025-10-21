import logging
import json
import yaml

from typing import (Any, Dict, List, Set, Tuple, Optional, DefaultDict)
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from pathlib import Path

from .plugin import ValidatorPlugin
from .plugins import get_plugins

log = logging.getLogger(__name__)

class ConfigValidator:
    """
    Orchestrates the validation process, including file discovery,
    concurrent processing, and reporting.
    """

    def __init__(self, directory: Path, max_workers: int = 10):
        self.directory = directory
        self.max_workers = max_workers
        
        # State for reporting
        self.valid_files: List[str] = []
        self.invalid_files: Dict[str, List[str]] = {}
        self.registry_counts: DefaultDict[str, int] = defaultdict(int)
        self.total_issues = 0

        self.plugins: List[ValidatorPlugin] = get_plugins()

    def discover_files(self) -> Set[Path]:
        """Recursively finds all .yaml and .yml files."""

        log.info(f"Scanning for config files in {self.directory}...")
        files = set(self.directory.rglob("*.yaml"))
        files.update(self.directory.rglob("*.yml"))
        log.info(f"Found {len(files)} config files.")
        return files

    def validate_file(self, file_path: Path) -> Tuple[Path, List[str], Optional[str]]:
        """
        Validates a single file and returns its path, a list of errors,
        and the registry name if validation succeeds.
        """

        errors: List[str] = []
        registry: Optional[str] = None
        
        try:
            with file_path.open('r') as f:
                config = yaml.safe_load(f)
            
            if not isinstance(config, dict):
                errors.append("File does not contain a valid YAML dictionary.")
                return file_path, errors, None
            
            # Run all registered plugins
            for plugin in self.plugins:
                errors.extend(plugin.validate(config, file_path))
            
            # If valid, extract registry for report
            if not errors:
                try:
                    # Assumes ImagePlugin has already validated the format
                    registry = config.get('image', '').split('/')[0]
                except (AttributeError, IndexError):
                    pass  # This should be caught by ImagePlugin, but good to be safe

        except yaml.YAMLError as e:
            errors.append(f"YAML parsing error: {e}")
        except IOError as e:
            errors.append(f"I/O error reading file: {e}")
        except Exception as e:
            errors.append(f"An unexpected error occurred: {e}")
            log.exception(f"Unexpected error validating {file_path}")

        return file_path, errors, registry

    def reset_state(self) -> None:
        """Resets the internal report state for a new run."""

        self.valid_files = []
        self.invalid_files = {}
        self.registry_counts = defaultdict(int)
        self.total_issues = 0

    def run_validation(self) -> Dict[str, Any]:
        """Runs validation concurrently on all discovered files."""

        files = self.discover_files()
        self.reset_state()

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self.validate_file, f): f for f in files}
            
            for future in futures:
                file_path, errors, registry = future.result()
                
                # Use relative paths for cleaner reports
                str_path = str(file_path.relative_to(self.directory))
                
                if errors:
                    self.invalid_files[str_path] = errors
                    self.total_issues += len(errors)
                else:
                    self.valid_files.append(str_path)
                    if registry:
                        self.registry_counts[registry] += 1
        
        log.info("Validation run complete.")
        return self.generate_report()

    def generate_report(self) -> Dict[str, Any]:
        """Generates the structured JSON report data."""

        report = {
            "summary": {
                "total_files_scanned": len(self.valid_files) + len(self.invalid_files),
                "valid_files_count": len(self.valid_files),
                "invalid_files_count": len(self.invalid_files),
                "total_issues_found": self.total_issues,
            },
            "registry_counts": self.registry_counts,
            "valid_files": self.valid_files,
            "invalid_files": self.invalid_files,
        }
        return report

    def print_summary_and_save(self, report: Dict[str, Any], output_file: Path) -> None:
        """Saves the full report to disk and prints a summary to stdout."""

        # 1. Save report to disk
        try:
            with output_file.open('w') as f:
                json.dump(report, f, indent=2)
            log.info(f"Full report saved to {output_file}")
        except IOError as e:
            log.error(f"Failed to write report to {output_file}: {e}")

        # 2. Print summary to standard output
        summary = report['summary']
        print("\n--- Validation Summary ---")
        print(f"  Total Files Scanned: {summary['total_files_scanned']}")
        print(f"  Valid Files:         {summary['valid_files_count']}")
        print(f"  Invalid Files:       {summary['invalid_files_count']}")
        print(f"  Total Issues Found:  {summary['total_issues_found']}")
        
        print("\nRegistry Counts:")
        if report['registry_counts']:
            for registry, count in report['registry_counts'].items():
                print(f"  - {registry}: {count} services")
        else:
            print("  (No valid registries found)")
        
        if report['invalid_files']:
            print("\n--- Invalid Files ---")
            for file, errors in report['invalid_files'].items():
                print(f"File: {file}:")
                for error in errors:
                    print(f"\t Failed: {error}")
        print("\n")
