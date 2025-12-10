"""
use_cases/analysis_service.py
Main analysis orchestration service
"""

import pandas as pd
from typing import List

from domain.entities import CellKpi, AggregatedKpi
from infrastructure.csv_repository import CsvRepository
from use_cases.throughput_analyzer import ThroughputAnalyzer
from use_cases.ta_analyzer import TaAnalyzer
from use_cases.remark_assigner import RemarkAssigner


class AnalysisService:
    """Orchestrates the complete analysis workflow"""

    def __init__(self, repository: CsvRepository):
        self.repository = repository
        self.throughput_analyzer = ThroughputAnalyzer()
        self.ta_analyzer = TaAnalyzer()
        self.remark_assigner = RemarkAssigner()

    def analyze(self, tdd_file: str, fdd_file: str, output_file: str) -> str:
        """
        Execute complete analysis workflow
        """
        # Step 1: Load and merge data
        df = self.repository.load_and_merge(tdd_file, fdd_file)

        # Step 2: Convert to entities
        cell_kpis = self.repository.to_entities(df)

        # Step 3: Calculate user DL throughput and create aggregated KPIs
        aggregated_kpis = self._create_aggregated_kpis(cell_kpis)

        # Step 4: Aggregate by tower-sector-band
        aggregated_kpis = self.throughput_analyzer.aggregate_throughput(aggregated_kpis)

        # Step 5: Calculate balance status
        aggregated_kpis = self.throughput_analyzer.calculate_balance_status(aggregated_kpis)

        # Step 6: Calculate TA profile
        aggregated_kpis = self.ta_analyzer.calculate_ta_profile(aggregated_kpis)

        # Step 7: Get tower-sector overall status
        tower_sector_status = self.throughput_analyzer.get_tower_sector_status_map(aggregated_kpis)

        # Step 8: Assign remarks
        aggregated_kpis = self.remark_assigner.assign_remarks(aggregated_kpis, tower_sector_status)

        # Step 9: Convert to DataFrame and save
        result_df = self._kpis_to_dataframe(aggregated_kpis)
        self.repository.save_results(result_df, output_file)

        return f"Analysis completed. {len(aggregated_kpis)} records processed."

    def _create_aggregated_kpis(self, cell_kpis: List[CellKpi]) -> List[AggregatedKpi]:
        """Convert cell KPIs to aggregated KPIs with calculated throughput"""
        aggregated = []

        for cell_kpi in cell_kpis:
            agg_kpi = AggregatedKpi(
                towerid=cell_kpi.towerid,
                sector=cell_kpi.sector,
                band=cell_kpi.band,
                user_dl_throughput=cell_kpi.user_dl_throughput,
                avg_ta=cell_kpi.avg_ta,
                cell_availability=cell_kpi.cell_availability
            )
            aggregated.append(agg_kpi)

        return aggregated

    def _kpis_to_dataframe(self, kpis: List[AggregatedKpi]) -> pd.DataFrame:
        """Convert list of aggregated KPIs to DataFrame + FLAG"""
        data = []

        for kpi in kpis:
            # FLAG:
            # Balance & stepping  -> OK
            # lainnya             -> NOK
            if kpi.status == "Balance" and kpi.ta_profile.lower() == "stepping":
                flag = "OK"
            else:
                flag = "NOK"

            data.append({
                "towerid": kpi.towerid,
                "sector": kpi.sector,
                "band": kpi.band,
                "user_dl_throughput": round(kpi.user_dl_throughput, 2),
                "status": kpi.status,
                "avg_ta": round(kpi.avg_ta, 2),
                "ta_profile": kpi.ta_profile,
                "remark": kpi.remark,
                "flag": flag,
            })

        return pd.DataFrame(data)
