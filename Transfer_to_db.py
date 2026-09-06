import pandas as pd
import sqlite3
from class_file import Data_processing


# Instantiate the class 
engineer = Data_processing(r"C:\Users\HP\Desktop\Import pricing risk and FX\fx_import_raw_dataset.csv")

# 4. Extract the final engineered data
df_engineered = engineer.get_modified_data()

# checking values in 
print(df_engineered['Funding_Source'].value_counts())
print(engineer.data_frame.groupby('Funding_Source')['applied_fx_rate'].describe())

#  Push to SQLite database
conn = sqlite3.connect('currency_market.db')
df_engineered.to_sql('import_ledgers', conn, if_exists='replace', index=False)
conn.close()

print("Data has been successfully transferred to the database.")