from EDA import display_summary, load_data, modify_columns, visualize_distribution
import pandas as pd
import numpy as np

class Data_processing:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data_frame = load_data(self.file_path)
        self.data_frame = self.data_frame.copy()  # Create a copy of the loaded data frame to avoid modifying the original data
        self._run_pipeline(self.data_frame)

    # automatically run the data processing pipeline when an instance is created
    def _run_pipeline(self, df):
        self.date_to_objects()
        self.seeding_exchange_rate()
        self.clean_numeric_columns()      # ADDED: convert Price/Quantity to numeric before imputing
        self.impute_missing_values()      # ADDED: fill missing Price/Quantity/Funding_Source/Purchase_date
        self.normalize_funding_source()
        self.calculate_total_cost()
       
    def date_to_objects(self):
        self.data_frame['Purchase_date'] = pd.to_datetime(self.data_frame['Purchase_date'], errors='coerce')
        self.data_frame['import_quarter'] = self.data_frame['Purchase_date'].dt.to_period('Q').astype(str)
        return self

    def clean_numeric_columns(self, price_column='Price', quantity_column='Quantity'):
        self.data_frame[price_column] = pd.to_numeric(self.data_frame[price_column], errors='coerce')
        self.data_frame[quantity_column] = pd.to_numeric(self.data_frame[quantity_column], errors='coerce')
        return self

    def impute_missing_values(self, price_column='Price', quantity_column='Quantity'):
        # Group-median imputation for Price and Quantity
        self.data_frame[price_column] = self.data_frame.groupby(['Supplier', 'Item'])[price_column].transform(
            lambda x: x.fillna(x.median())
        )
        self.data_frame[quantity_column] = self.data_frame.groupby(['Supplier', 'Item'])[quantity_column].transform(
            lambda x: x.fillna(x.median())
        )
        # Fallback in case a whole (Supplier, Item) group had zero valid values
        self.data_frame[price_column] = self.data_frame[price_column].fillna(self.data_frame[price_column].median())
        self.data_frame[quantity_column] = self.data_frame[quantity_column].fillna(self.data_frame[quantity_column].median())

        # Funding source: default missing rows to 'official bank letter'
        self.data_frame['Funding_Source'] = self.data_frame['Funding_Source'].fillna('official bank letter')

        # Purchase date: forward-fill remaining missing dates
        self.data_frame['Purchase_date'] = self.data_frame['Purchase_date'].ffill()

        return self

    def seeding_exchange_rate(self):
        quarter_official_rates = {
            '2023Q1': 4.82, '2023Q2': 4.82, '2023Q3': 4.85, '2023Q4': 4.85,
            '2024Q1': 4.85, '2024Q2': 4.88, '2024Q3': 4.90, '2024Q4': 5.00,
            '2025Q1': 5.20, '2025Q2': 5.30, '2025Q3': 5.50, '2025Q4': 5.80,
            '2026Q1': 6.10, '2026Q2': 6.25, '2026Q3': 6.35, '2026Q4': 6.50
        }

        self.data_frame['official_fx_rate'] = self.data_frame['import_quarter'].map(quarter_official_rates).fillna(4.80)

        np.random.seed(42)  # Set a random seed for reproducibility
        currency_rates = np.random.uniform(1.20, 1.40, size=len(self.data_frame))
        self.data_frame['parallel_fx_rate'] = self.data_frame['official_fx_rate'] * currency_rates
        return self  
 
    def normalize_funding_source(self):
        self.data_frame['Funding_Source'] = (
            self.data_frame['Funding_Source'].astype(str).str.strip().str.lower()
        )
        funding_source_map = {
        'official bank letter': 'official bank letter',
        'official  bank letter': 'official bank letter',   # double space typo
        'bank letter': 'official bank letter',
        'parallel cash': 'parallel cash',
        'parallel-cash': 'parallel cash',
        'cash (parallel)': 'parallel cash',
        'tbd': None,        # junk -> treat as missing
        'unknown': None,    # junk -> treat as missing
        'n/a': None,
        'nan': None,
    }
        self.data_frame['Funding_Source'] = self.data_frame['Funding_Source'].map(funding_source_map)

    # deafult missing rows to 'official bank letter'
        self.data_frame['Funding_Source'] = self.data_frame['Funding_Source'].fillna('official bank letter')
        return self
    
    def calculate_total_cost(self , price_column='Price', quantity_column='Quantity' ):
  
        self.data_frame['applied_fx_rate'] = np.where(
        self.data_frame['Funding_Source'] == 'official bank letter',self.data_frame['official_fx_rate'],self.data_frame['parallel_fx_rate'])
        self.data_frame['total_cost'] = self.data_frame[quantity_column] * self.data_frame[price_column]*self.data_frame['applied_fx_rate']
        return self

    def get_modified_data(self):
        return self.data_frame