"""
use_cases/remark_assigner.py
Business logic for assigning remarks based on KPI rules
"""

from typing import List, Dict

from domain.entities import AggregatedKpi, TowerSectorKey
from domain.config import config


class RemarkAssigner:
    """Assigns remark classifications based on business rules"""

    def assign_remarks(
        self,
        kpis: List[AggregatedKpi],
        tower_sector_status: Dict[TowerSectorKey, str]
    ) -> List[AggregatedKpi]:
        """
        Assign remarks to each KPI based on business rules

        Rules (in priority order):
        1. Cell_Availability > 50 and User_DL_Throughput == 0 → "Sleeping Cells"
        2. Cell_Availability == 0 and User_DL_Throughput == 0 → "Cells Disabled"
        3. User_DL_Throughput < 3 and all bands balanced → "LTC Need Add Band"
        4. User_DL_Throughput < 3 and any band unbalanced → "LTC Need Optimizations"
        5. User_DL_Throughput >= 3 and all bands balanced → "OK"
        6. User_DL_Throughput >= 3 and any band unbalanced → "Need Optimizations"
        7. Otherwise → "Non LTC"
        """

        for kpi in kpis:
            ts_key = TowerSectorKey(kpi.towerid, kpi.sector)
            sector_status = tower_sector_status.get(ts_key, "Balance")

            # Rule 1: Sleeping Cells
            if (
                kpi.cell_availability > config.sleeping_cell_availability_threshold
                and kpi.user_dl_throughput == 0
            ):
                kpi.remark = "Sleeping Cells"
                continue

            # Rule 2: Cells Disabled
            if kpi.cell_availability == 0 and kpi.user_dl_throughput == 0:
                kpi.remark = "Cells Disabled"
                continue

            # Rule 3: LTC Need Add Band
            if (
                kpi.user_dl_throughput < config.low_throughput_threshold
                and sector_status == "Balance"
            ):
                kpi.remark = "LTC Need Add Band"
                continue

            # Rule 4: LTC Need Optimizations
            if (
                kpi.user_dl_throughput < config.low_throughput_threshold
                and sector_status == "Unbalance"
            ):
                kpi.remark = "LTC Need Optimizations"
                continue

            # Rule 5: OK
            if (
                kpi.user_dl_throughput >= config.low_throughput_threshold
                and sector_status == "Balance"
            ):
                kpi.remark = "OK"
                continue

            # Rule 6: Need Optimizations
            if (
                kpi.user_dl_throughput >= config.low_throughput_threshold
                and sector_status == "Unbalance"
            ):
                kpi.remark = "Need Optimizations"
                continue

            # Rule 7: Non LTC (default)
            kpi.remark = "Non LTC"

        return kpis
