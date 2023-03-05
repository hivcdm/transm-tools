#!/bin/bash

# Set the directory name prefix
prefix="dir"

# Set the number of files per directory
num_files_per_dir=5

# Create an array of all the files in the current directory
files=(*)

# Determine the number of directories needed
num_dirs=$(( (${#files[@]} + $num_files_per_dir - 1) / $num_files_per_dir ))

# Loop over the directories
for (( i=1; i<=$num_dirs; i++ ))
do
  # Create the directory
  dir_name="$prefix$i"
  mkdir -p "$dir_name"

  # Move the files into the directory
  start=$(( ($i-1) * $num_files_per_dir ))
  end=$(( $i * $num_files_per_dir ))
  for file in "${files[@]:$start:$num_files_per_dir}"
  do
    mv "$file" "$dir_name"
  done
done
