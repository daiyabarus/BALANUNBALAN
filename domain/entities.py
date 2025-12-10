"""
domain/entities.py
Core domain entities and value objects
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class CellKpi:
    """Represents raw cell KPI data"""
    towerid: str
    cellid: str
    sector: Optional[str]
    band: Optional[str]
    dl_thp_num: float
    dl_thp_den: float
    avg_ta: float
    cell_availability: float
    
    @property
    def user_dl_throughput(self) -> float:
        """Calculate user DL throughput"""
        if self.dl_thp_den == 0 or self.dl_thp_den != self.dl_thp_den:  # Check for 0 or NaN
            return 0.0
        return self.dl_thp_num / self.dl_thp_den


@dataclass
class AggregatedKpi:
    """Represents aggregated KPI for tower-sector-band"""
    towerid: str
    sector: str
    band: str
    user_dl_throughput: float
    avg_ta: float
    cell_availability: float
    status: str = "Balance"
    ta_profile: str = "stepping"
    remark: str = ""
    
    def __post_init__(self):
        """Validate data types"""
        if not isinstance(self.towerid, str):
            self.towerid = str(self.towerid)
        if not isinstance(self.sector, str):
            self.sector = str(self.sector)
        if not isinstance(self.band, str):
            self.band = str(self.band)


@dataclass
class TowerSectorKey:
    """Composite key for tower-sector grouping"""
    towerid: str
    sector: str
    
    def __hash__(self):
        return hash((self.towerid, self.sector))
    
    def __eq__(self, other):
        if not isinstance(other, TowerSectorKey):
            return False
        return self.towerid == other.towerid and self.sector == other.sector