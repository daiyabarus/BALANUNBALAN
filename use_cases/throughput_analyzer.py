"""
use_cases/throughput_analyzer.py
Throughput analysis and balance classification
"""

from typing import Dict, List
from collections import defaultdict

from domain.entities import AggregatedKpi, TowerSectorKey
from domain.config import config


class ThroughputAnalyzer:
    """Analyzes throughput and determines balance status"""

    def aggregate_throughput(self, kpis: List[AggregatedKpi]) -> List[AggregatedKpi]:
        """
        Aggregate throughput by tower-sector-band and calculate averages
        """
        groups = defaultdict(list)
        for kpi in kpis:
            key = (kpi.towerid, kpi.sector, kpi.band)
            groups[key].append(kpi)

        aggregated: List[AggregatedKpi] = []
        for key, group in groups.items():
            towerid, sector, band = key

            avg_throughput = sum(k.user_dl_throughput for k in group) / len(group)
            avg_ta = sum(k.avg_ta for k in group) / len(group)
            avg_availability = sum(k.cell_availability for k in group) / len(group)

            agg_kpi = AggregatedKpi(
                towerid=towerid,
                sector=sector,
                band=band,
                user_dl_throughput=avg_throughput,
                avg_ta=avg_ta,
                cell_availability=avg_availability,
            )
            aggregated.append(agg_kpi)

        return aggregated

    def calculate_balance_status(self, kpis: List[AggregatedKpi]) -> List[AggregatedKpi]:
        """
        Calculate throughput balance status for each tower-sector-band.

        Rule:
        - Hitung rata-rata throughput per tower-sector.
        - Band dianggap "Unbalance" jika deviasi relatif terhadap rata-rata
          lebih besar dari throughput_gap_threshold (%).
        - Dengan demikian tidak ada band yang otomatis "Balance" hanya karena
          throughput-nya paling rendah; semua ikut aturan gap terhadap rata-rata.
        """
        tower_sector_groups: Dict[TowerSectorKey, List[AggregatedKpi]] = defaultdict(list)
        for kpi in kpis:
            key = TowerSectorKey(kpi.towerid, kpi.sector)
            tower_sector_groups[key].append(kpi)

        for ts_key, group in tower_sector_groups.items():
            if len(group) == 1:
                # Only one band, automatically balanced
                group[0].status = "Balance"
                continue

            # Average throughput for this tower-sector
            avg_sector_tp = sum(k.user_dl_throughput for k in group) / len(group)

            for kpi in group:
                if avg_sector_tp == 0:
                    gap_pct = 0
                else:
                    gap_pct = abs(kpi.user_dl_throughput - avg_sector_tp) / avg_sector_tp * 100

                if gap_pct > config.throughput_gap_threshold:
                    kpi.status = "Unbalance"
                else:
                    kpi.status = "Balance"

        return kpis

    def get_tower_sector_status_map(self, kpis: List[AggregatedKpi]) -> Dict[TowerSectorKey, str]:
        """
        Get overall balance status for each tower-sector combination.

        Returns "Balance" only if ALL bands are balanced, otherwise "Unbalance".
        Ini memastikan jika ada satu band saja Unbalance,
        semua remark di sektor tersebut memakai kategori optimasi.
        """
        status_map: Dict[TowerSectorKey, str] = {}

        tower_sector_groups: Dict[TowerSectorKey, List[AggregatedKpi]] = defaultdict(list)
        for kpi in kpis:
            key = TowerSectorKey(kpi.towerid, kpi.sector)
            tower_sector_groups[key].append(kpi)

        for ts_key, group in tower_sector_groups.items():
            has_unbalance = any(kpi.status == "Unbalance" for kpi in group)
            status_map[ts_key] = "Unbalance" if has_unbalance else "Balance"

        return status_map
