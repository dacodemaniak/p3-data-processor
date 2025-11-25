from typing import Dict, Any, List
from dataclasses import dataclass, field
import pandas as pd

@dataclass
class PipelineContext:
    """Shared context for passing data between processors in the chain"""
    
    # Input/output configuration
    input_file: str
    output_file: str = None
    
    # Processing configuration
    config: Dict[str, Any] = field(default_factory=dict)
    
    # Results and metrics from each processor
    results: Dict[str, Any] = field(default_factory=dict)
    
    # Statistics and reports
    statistics: Dict[str, Any] = field(default_factory=dict)
    
    # Error handling
    errors: List[str] = field(default_factory=list)
    
    def add_result(self, processor_name: str, result: Any):
        """Add result from a processor"""
        self.results[processor_name] = result
    
    def add_statistic(self, key: str, value: Any):
        """Add statistical information"""
        self.statistics[key] = value
    
    def add_error(self, error: str):
        """Add error message"""
        self.errors.append(error)