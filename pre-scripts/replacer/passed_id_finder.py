
import os
import csv

number_list = []

# Loop through all directories in the current directory
for dirname in os.listdir("."):
    if dirname.startswith("outputs_50K_") and os.path.isdir(dirname):
        csv_file = os.path.join(dirname, "PassedIDs_list.csv")

        if os.path.isfile(csv_file):
            with open(csv_file, "r") as csvfile:
                csvreader = csv.reader(csvfile)
                next(csvreader)  # Skip the header row
                for row in csvreader:
                    number_list.append(int(row[0]))


# Write number_list to a CSV file
with open("number_list.csv", "w", newline="") as csvfile:
    csvwriter = csv.writer(csvfile)
    for number in number_list:
        csvwriter.writerow([number])