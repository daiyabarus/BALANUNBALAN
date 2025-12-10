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
        1. Cell_Availability > threshold and User_DL_Throughput == 0 → "Sleeping Cells"
        2. Cell_Availability == 0 and User_DL_Throughput == 0 → "Cells Disabled"
        3. Band 850 & User_DL_Throughput < 1.5 → "LTC Need Optimizations"
        4. (Non‑850) User_DL_Throughput < 3 and sector Balance → "LTC Need Add Band"
        5. (Non‑850) User_DL_Throughput < 3 and sector Unbalance → "LTC Need Optimizations"
        6. (Non‑850) User_DL_Throughput >= 3 and sector Balance → "OK"
        7. (Non‑850) User_DL_Throughput >= 3 and sector Unbalance → "Need Optimizations"
        8. Otherwise → "Non LTC"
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

            # Rule 3: Band 850 throughput < 1.5 Mbps → LTC Need Optimizations
            if kpi.band == "850" and kpi.user_dl_throughput < 1.5:
                kpi.remark = "LTC Need Optimizations"
                continue

            # Untuk band selain 850, pakai rule LTC/non-LTC
            if kpi.band != "850":
                # Rule 4: LTC Need Add Band
                if (
                    kpi.user_dl_throughput < config.low_throughput_threshold
                    and sector_status == "Balance"
                ):
                    kpi.remark = "LTC Need Add Band"
                    continue

                # Rule 5: LTC Need Optimizations
                if (
                    kpi.user_dl_throughput < config.low_throughput_threshold
                    and sector_status == "Unbalance"
                ):
                    kpi.remark = "LTC Need Optimizations"
                    continue

                # Rule 6: OK
                if (
                    kpi.user_dl_throughput >= config.low_throughput_threshold
                    and sector_status == "Balance"
                ):
                    kpi.remark = "OK"
                    continue

                # Rule 7: Need Optimizations
                if (
                    kpi.user_dl_throughput >= config.low_throughput_threshold
                    and sector_status == "Unbalance"
                ):
                    kpi.remark = "Need Optimizations"
                    continue

            # Rule 8: Non LTC
            kpi.remark = "Non LTC"

        return kpis
