"""
domain/config.py
Configuration loader and constants
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional


class ConfigLoader:
    """Loads configuration from JSON file"""
    
    _instance: Optional['ConfigLoader'] = None
    _config: Optional[Dict] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._config is None:
            self._load_config()
    
    def _load_config(self):
        """Load configuration from JSON file"""
        # Try multiple locations for config file
        possible_paths = [
            Path("config.json"),  # Same directory as script
            Path(__file__).parent.parent / "config.json",  # Project root
            Path.cwd() / "config.json",  # Current working directory
        ]
        
        config_path = None
        for path in possible_paths:
            if path.exists():
                config_path = path
                break
        
        if config_path is None:
            raise FileNotFoundError(
                "config.json not found. Please ensure config.json exists in the project root."
            )
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = json.load(f)
    
    def reload(self):
        """Reload configuration from file"""
        self._config = None
        self._load_config()
    
    @property
    def cell_id_mapping(self) -> Dict[str, List[str]]:
        """Get cell ID to sector/band mapping"""
        return self._config.get('cell_id_mapping', {})
    
    @property
    def throughput_gap_threshold(self) -> float:
        """Get throughput gap threshold (percent)"""
        return self._config.get('thresholds', {}).get('throughput_gap_percent', 10)
    
    @property
    def ta_gap_threshold(self) -> float:
        """Get TA gap threshold (percent)"""
        return self._config.get('thresholds', {}).get('ta_gap_percent', 30)
    
    @property
    def low_throughput_threshold(self) -> float:
        """Get low throughput threshold (Mbps)"""
        return self._config.get('thresholds', {}).get('low_throughput_mbps', 3)
    
    @property
    def sleeping_cell_availability_threshold(self) -> float:
        """Get sleeping cell availability threshold (percent)"""
        return self._config.get('thresholds', {}).get('sleeping_cell_availability_percent', 50)
    
    @property
    def column_mapping(self) -> Dict[str, int]:
        """Get column index mapping"""
        return self._config.get('column_mapping', {})
    
    @property
    def tower_id_pattern(self) -> str:
        """Get regex pattern for tower ID extraction"""
        return self._config.get('tower_id_pattern', r"#([^#]+)#")


# Singleton instance
config = ConfigLoader()

# Legacy constants for backward compatibility
CELL_ID_MAPPING = config.cell_id_mapping
COLUMN_MAPPING = config.column_mapping
THROUGHPUT_GAP_THRESHOLD = config.throughput_gap_threshold
TA_GAP_THRESHOLD = config.ta_gap_threshold
LOW_THROUGHPUT_THRESHOLD = config.low_throughput_threshold
SLEEPING_CELL_AVAILABILITY_THRESHOLD = config.sleeping_cell_availability_threshold
TOWER_ID_PATTERN = config.tower_id_pattern