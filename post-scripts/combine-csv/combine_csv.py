import pandas as pd
import numpy as np

df1 = pd.read_csv('CalibOutputs_list_gap_2001-4000.csv', sep=',')
df2 = pd.read_csv('surrogated_gap_2001-4000.csv', sep=',')
df3 = pd.read_csv('demographic_mean_gaps_by_ids_2001-4000.csv', sep=',')

# return df1, df2 columns names
df1_columns = df1.columns.tolist()
df2_columns = df2.columns.tolist()
df3_columns = df3.columns.tolist()

# return common columns
common_columns = list(set(df1_columns) & set(df2_columns))
print("Common columns:", common_columns)

# Now remove these columns from df2 except 'ID' because these were predicted columns
columns_to_drop = [col for col in common_columns if col != 'ID']
df2 = df2.drop(columns=columns_to_drop)

print("df2 columns after merge:", df2.columns.tolist())
print("df1 columns after merge:", df1.columns.tolist())
print("df3 columns after merge:", df3.columns.tolist())

results = df2.merge(df1, on = "ID", how='inner')
results = results.merge(df3, on = "ID", how='inner')

results.to_csv('combined_passed_gaps_2001-4000.csv', sep=',', index=False)
