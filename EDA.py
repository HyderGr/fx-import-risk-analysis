import numpy as np
import pandas as pd 
import matplotlib.pyplot as plt
import seaborn as sns


# a function to load data from a CSV file 
def load_data(file_path):
    try :
        data_frame = pd.read_csv(file_path)
        return data_frame
    except Exception as e:
        print(f"Error loading data from {file_path}: {e}")
        return pd.DataFrame()

# display summary of the data frame
def display_summary(data_frame):
    print("Data Summary:")
    print(data_frame.info())
    print("\nMissing Values:")
    print(data_frame.isnull().sum())
    print("\nDescriptive Statistics:")
    print(data_frame.describe())

# visualize the distribution of a specific column
def visualize_distribution(data_frame, column_name):
    plt.figure(figsize=(10, 6))
    sns.histplot(data_frame[column_name].dropna(), kde=True, bins=30)
    plt.title(f'Distribution of {column_name}')
    plt.xlabel(column_name)
    plt.ylabel('Frequency')
    plt.show()

# a function to modify the dataset columns based on specific conditions
def modify_columns(data_frame):
    
    # Adding a column 'purchase date' 
    data_frame['Purchase_Date'] = pd.to_datetime('2024-01-01')  # Assuming a fixed purchase date for demonstration

    # Adding a column 'official exchange rate'
    data_frame['Exchange_Rate'] = 7.85  # Assuming a fixed exchange rate for demonstration

    # Adding a column 'parallel exchange rate'
    data_frame['Parallel_Exchange_Rate'] = 9.85  # Assuming a fixed exchange rate for demonstration

    #'funding source' column is either 'official bank letter' or 'parallel cash' initailly
    data_frame['Funding_Source'] = (
        data_frame['Funding_Source']
        .where(data_frame['Funding_Source'].isin(['official bank letter', 'parallel cash']))
    )
    data_frame['Funding_Source'] = data_frame['Funding_Source'].fillna('official bank letter') # Assuming 'official bank letter' as default 

    data_frame['Funding_Source'] = pd.Categorical(  # Convert to categorical
        data_frame['Funding_Source'],
        categories=['official bank letter', 'parallel cash']
    )

    # Adding a column 'applied exchange rate' using mapping based on 'funding source'
    data_frame['Applied_Rate'] = np.where(
    data_frame['Funding_Source'] == 'official bank letter',
    data_frame['Exchange_Rate'],
    data_frame['Parallel_Exchange_Rate'])

    # Adding a column 'total cost in local currency'
    data_frame['Total_cost_LYD'] = data_frame['Price'] * data_frame['Exchange_Rate'] * data_frame['Quantity']
    return data_frame

def validate_data(data_frame):
    # Check for missing values
    missing_values = data_frame.isnull().sum()
    print("Missing Values:\n", missing_values)

    # Check for duplicates
    duplicates = data_frame.duplicated().sum()
    print("Number of duplicate rows:", duplicates)

    # validation for 'Price' and 'Quantity' columns
    data_frame['is_valid'] = (data_frame['Price'].notna()) and (data_frame['Price'] > 0) and (data_frame['Quantity'].notna()) and (data_frame['Quantity'] > 0)

    
    # Check for outliers in 'Price' column using IQR
    Q1 = data_frame['Price'].quantile(0.25)
    Q3 = data_frame['Price'].quantile(0.75)
    IQR = Q3 - Q1
    outliers = data_frame[(data_frame['Price'] < (Q1 - 1.5 * IQR)) | (data_frame['Price'] > (Q3 + 1.5 * IQR))]
    print("Number of outliers in 'Price':", outliers.shape[0])

# main function to execute the EDA process
def main():
    # Load the data
    data_frame = load_data('products.csv')
    
    # Display summary of the data
    display_summary(data_frame)
    
    # Validate the data
    validate_data(data_frame)
    
    # Visualize distribution of a specific column (e.g., 'price')
    visualize_distribution(data_frame, 'Price')

if __name__ == "__main__":
    main()