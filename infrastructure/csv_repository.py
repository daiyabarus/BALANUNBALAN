"""
infrastructure/csv_repository.py
CSV data access layer
"""

import pandas as pd
import re
from typing import List
from pathlib import Path

from domain.entities import CellKpi
from domain.config import config


class CsvRepository:
    """Repository for CSV data operations"""
    
    def load_and_merge(self, tdd_file: str, fdd_file: str) -> pd.DataFrame:
        """Load and merge TDD and FDD CSV files with schema normalization"""
        # Read both files
        df_tdd = pd.read_csv(tdd_file)
        df_fdd = pd.read_csv(fdd_file)
        
        # Normalize column names by position
        df_tdd = self._normalize_columns(df_tdd)
        df_fdd = self._normalize_columns(df_fdd)
        
        # Merge
        df = pd.concat([df_tdd, df_fdd], ignore_index=True)
        
        # Clean and transform data
        df = self._clean_data(df)
        df = self._extract_towerid(df)
        df = self._map_sector_band(df)
        
        return df
    
    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize column names to unified schema"""
        new_df = df.copy()
        col_map = config.column_mapping
        cols = list(df.columns)
        rename_map = {
            cols[col_map['managed_element']]: 'managed_element',
            cols[col_map['cellid']]: 'cellid',
            cols[col_map['dl_thp_num']]: 'dl_thp_num',
            cols[col_map['dl_thp_den']]: 'dl_thp_den',
            cols[col_map['avg_ta']]: 'avg_ta',
            cols[col_map['cell_availability']]: 'cell_availability'
        }
        
        new_df.rename(columns=rename_map, inplace=True)
        return new_df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean numeric columns (remove commas, percent signs)"""
        numeric_cols = ['dl_thp_num', 'dl_thp_den', 'avg_ta', 'cell_availability']
        
        for col in numeric_cols:
            if col in df.columns:
                # Convert to string first
                df[col] = df[col].astype(str)
                
                # Remove commas and percent signs
                df[col] = df[col].str.replace(',', '', regex=False)
                df[col] = df[col].str.replace('%', '', regex=False)
                
                # Convert to numeric, coerce errors to NaN
                df[col] = pd.to_numeric(df[col], errors='coerce')
                
                # Fill NaN with 0 for calculations
                df[col] = df[col].fillna(0)
        
        return df
    
    def _extract_towerid(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract tower ID using regex pattern"""
        pattern = config.tower_id_pattern
        
        def extract_tower(managed_element: str) -> str:
            if pd.isna(managed_element):
                return "UNKNOWN"
            
            match = re.search(pattern, str(managed_element))
            if match:
                return match.group(1)
            return "UNKNOWN"
        
        df['towerid'] = df['managed_element'].apply(extract_tower)
        return df
    
    def _map_sector_band(self, df: pd.DataFrame) -> pd.DataFrame:
        """Map cellid to sector and band"""
        cell_mapping = config.cell_id_mapping
        
        def map_cell(cellid) -> tuple:
            cellid_str = str(int(cellid)) if pd.notna(cellid) else "0"
            
            if cellid_str in cell_mapping:
                sector, band = cell_mapping[cellid_str]
                return sector, band
            return None, None
        
        df[['sector', 'band']] = df['cellid'].apply(
            lambda x: pd.Series(map_cell(x))
        )
        
        return df
    
    def save_results(self, df: pd.DataFrame, output_file: str) -> None:
        """Save results to CSV file"""
        # Select and order output columns
        output_cols = [
            'towerid', 'sector', 'band', 'user_dl_throughput',
            'status', 'avg_ta', 'ta_profile', 'remark'
        ]
        
        # Ensure all columns exist
        for col in output_cols:
            if col not in df.columns:
                df[col] = ""
        
        # Rename for output
        df_output = df[output_cols].copy()
        df_output.columns = [
            'TowerID', 'Sector', 'Band', 'User DL Throughput (Mbps)',
            'Status', 'Average TA(m)', 'TA Profile', 'Remark'
        ]
        
        # Save to CSV
        df_output.to_csv(output_file, index=False)
    
    def to_entities(self, df: pd.DataFrame) -> List[CellKpi]:
        """Convert DataFrame to list of CellKpi entities"""
        entities = []
        
        for _, row in df.iterrows():
            if pd.isna(row['sector']) or pd.isna(row['band']):
                continue  # Skip unmapped cells
            
            entity = CellKpi(
                towerid=str(row['towerid']),
                cellid=str(int(row['cellid'])) if pd.notna(row['cellid']) else "0",
                sector=str(row['sector']),
                band=str(row['band']),
                dl_thp_num=float(row['dl_thp_num']),
                dl_thp_den=float(row['dl_thp_den']),
                avg_ta=float(row['avg_ta']),
                cell_availability=float(row['cell_availability'])
            )
            entities.append(entity)
        
        return entities