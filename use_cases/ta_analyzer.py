"""
use_cases/ta_analyzer.py
TA (Timing Advance) profile analysis
"""

from typing import List
from collections import defaultdict

from domain.entities import AggregatedKpi, TowerSectorKey
from domain.config import config


class TaAnalyzer:
    """Analyzes TA profiles and determines stepping status"""

    def calculate_ta_profile(self, kpis: List[AggregatedKpi]) -> List[AggregatedKpi]:
        """
        Calculate TA profile (stepping/unstepping) for each tower-sector-band.

        Rule:
        - Kelompokkan per tower-sector.
        - Jika hanya 1 band → default "stepping" (tidak bisa banding antar band).
        - Jika >1 band:
          * Hitung rata-rata avg_ta sektor.
          * Band dianggap "unstepping" jika deviasi relatif terhadap rata-rata
            lebih besar dari ta_gap_threshold (%), selain itu "stepping".
        """
        tower_sector_groups = defaultdict(list)
        for kpi in kpis:
            key = TowerSectorKey(kpi.towerid, kpi.sector)
            tower_sector_groups[key].append(kpi)

        for ts_key, group in tower_sector_groups.items():
            if len(group) == 1:
                # Only one band, default to stepping
                group[0].ta_profile = "stepping"
                continue

            # Average TA for this tower-sector
            avg_ta_sector = sum(k.avg_ta for k in group) / len(group)

            for kpi in group:
                if avg_ta_sector == 0:
                    ta_gap_pct = 0
                else:
                    ta_gap_pct = abs(kpi.avg_ta - avg_ta_sector) / avg_ta_sector * 100

                if ta_gap_pct > config.ta_gap_threshold:
                    kpi.ta_profile = "unstepping"
                else:
                    kpi.ta_profile = "stepping"

        return kpis
