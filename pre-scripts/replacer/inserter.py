import os
import glob
import csv

# List of numbers to choose from
number_list = []

# Read the numbers from the CSV file
with open("number_list.csv", "r") as csvfile:
    csvreader = csv.reader(csvfile)
    for row in csvreader:
        number_list.append(int(row[0]))

print("List of IDs found!")

# Star and end lines for different blocks in the code
line_to_insert = 974

# Path to the text file to replace the block of code with
replacement_file_path_1 = "treatment_files.xml"

# Create a directory to save the modified files
if not os.path.exists("modified_files"):
    os.makedirs("modified_files")

# Loop through each number in the number list
# for number in number_list:
#     print("Looking for ID = ", number)
    # Generate the filename pattern for this number
    # filename_pattern = f"*_{number}.xml"
    # batch_number = str(int(int(number)))  # str(int(int(number)/5.0))
    # Loop through each XML file in the current directory
for batch_number in range(1, 273):
    for root, dirs, files in os.walk("modified_files_archive/MIA_1300/MIAMI_BM_10_20_2022_EXP_XXIII_batch_"+batch_number):
        for file in files:
            # print ("Looking for ID= ", number)
            # Check if the file name matches the pattern for the current number
            if file.__contains__(".xml"):
                print("Found!")
                # Read the XML file into a string
                with open(os.path.join(root, file), "r") as f:
                    file_content = f.read()

                with open(replacement_file_path_1, "r") as f1:
                    replacement_content_1 = f1.read()

                file_lines = file_content.split("\n")
                file_lines[line_to_insert:line_to_insert+1] = replacement_content_1.split("\n")
                new_file_content = "\n".join(file_lines)

                # Create a new file path to save the modified file
                new_file_path = os.path.join("modified_files", os.path.basename(os.path.join(root, file)))
                print("File modified!")

                # Write the modified XML file to the new file path
                with open(new_file_path, "w") as f:
                    f.write(new_file_content)
            print("Not found!")
