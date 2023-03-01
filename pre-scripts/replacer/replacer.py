import os
import glob

# List of numbers to choose from
number_list = [1, 2, 3]

# Path to the text file to rplace the block of code with
replacement_file_path = "path/to/replacement/file.txt"

# Loop through each number in the number list
for number in number_list:
    # Generate the filename pattern for this number
    filename_pattern = f"*_{number}.xml"

    # Loop through each XML file that matches the pattern
    for file_path in glob.glob(filename_pattern):
        # Read the XML file into a string
        with open(file_path, "r") as f:
            file_content = f.read()

        # Replace lines 10 to 20 with the contents of the replacement file
        with open(replacement_file_path, "r") as f:
            replacement_content = f.read()

        file_lines = file_content.split("\n")
        file_lines[9:19] = replacement_content.split("\n")
        new_file_content = "\n".join(file_lines)

        # Write the modified XML file back to disk
        with open(file_path, "w") as f:
            f.write(new_file_content)
