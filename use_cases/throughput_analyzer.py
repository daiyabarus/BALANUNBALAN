"""
use_cases/throughput_analyzer.py
Throughput analysis and balance classification
"""

from typing import Dict, List
from collections import defaultdict

from domain.entities import AggregatedKpi, TowerSectorKey
from domain.config import config


# Band yang dipakai untuk kalkulasi balance
BALANCE_BANDS = {"1800", "2100", "2300F1", "2300F2"}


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
        - Hanya band 1800, 2100, 2300F1, 2300F2 yang dipakai
          untuk menghitung average throughput sektor.
        - Band 850 selalu diberi status "Balance" dan tidak mempengaruhi
          status sektor.
        - Band yang dihitung dianggap "Unbalance" jika deviasi relatif
          terhadap rata-rata (> throughput_gap_threshold %).
        """
        tower_sector_groups: Dict[TowerSectorKey, List[AggregatedKpi]] = defaultdict(list)
        for kpi in kpis:
            key = TowerSectorKey(kpi.towerid, kpi.sector)
            tower_sector_groups[key].append(kpi)

        for ts_key, group in tower_sector_groups.items():
            balance_candidates = [k for k in group if k.band in BALANCE_BANDS]

            if not balance_candidates:
                # Tidak ada band non‑850, semua dianggap Balance
                for kpi in group:
                    kpi.status = "Balance"
                continue

            if len(balance_candidates) == 1:
                # Hanya ada satu band non‑850, dia Balance secara default
                balance_candidates[0].status = "Balance"
                for kpi in group:
                    if kpi not in balance_candidates:
                        kpi.status = "Balance"
                continue

            avg_sector_tp = (
                sum(k.user_dl_throughput for k in balance_candidates)
                / len(balance_candidates)
            )

            for kpi in balance_candidates:
                if avg_sector_tp == 0:
                    gap_pct = 0
                else:
                    gap_pct = (
                        abs(kpi.user_dl_throughput - avg_sector_tp)
                        / avg_sector_tp
                        * 100
                    )

                if gap_pct > config.throughput_gap_threshold:
                    kpi.status = "Unbalance"
                else:
                    kpi.status = "Balance"

            # Band lain (misal 850) tidak ikut perhitungan → set Balance
            for kpi in group:
                if kpi not in balance_candidates:
                    kpi.status = "Balance"

        return kpis

    def get_tower_sector_status_map(self, kpis: List[AggregatedKpi]) -> Dict[TowerSectorKey, str]:
        """
        Get overall balance status for each tower-sector combination.

        Returns "Balance" only if ALL non-850 bands are balanced.
        Band 850 tidak mempengaruhi status sektor.
        """
        status_map: Dict[TowerSectorKey, str] = {}

        tower_sector_groups: Dict[TowerSectorKey, List[AggregatedKpi]] = defaultdict(list)
        for kpi in kpis:
            key = TowerSectorKey(kpi.towerid, kpi.sector)
            tower_sector_groups[key].append(kpi)

        for ts_key, group in tower_sector_groups.items():
            non_850 = [k for k in group if k.band in BALANCE_BANDS]
            if not non_850:
                status_map[ts_key] = "Balance"
                continue

            has_unbalance = any(kpi.status == "Unbalance" for kpi in non_850)
            status_map[ts_key] = "Unbalance" if has_unbalance else "Balance"

        return status_map
