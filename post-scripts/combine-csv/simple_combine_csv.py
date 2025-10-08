import pandas as pd

a = pd.read_csv("combined_passed_gaps_2000.csv")
b = pd.read_csv("combined_passed_gaps_2001-4000.csv")

out = pd.concat([a, b], ignore_index=True)
out.to_csv("combined_1-4000.csv", index=False)
