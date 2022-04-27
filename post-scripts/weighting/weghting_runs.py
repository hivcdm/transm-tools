import sys
import os

# For numerical computation
import numpy as np

# Plotting requirements!
import matplotlib.pyplot as plt
# Press the green button in the gutter to run the script.
import pandas as pd


# Extracting run ID
def extracting_id_from_file(generic, filename, file_ends_with):
    removed_extension_filename = filename.split('_')[-1].replace(".xls", '')
    removed_end = removed_extension_filename.replace(file_ends_with, '')
    return int(removed_end.replace(generic, ''))


generic = "MIAMI_test0_"

if __name__ == '__main__':
    # Command arguments:
    # Variables have "arg_" prefix showing the values are taken from the command line arguments:
    #
    # ~$: python3 RUN-Weighter.py <arg_year> <arg_month> <arg_path_to_batch> <arg_demographics>
    #
    #   first: arg_year) is the year and the (e.g. 1990)
    #   second: arg_month) is the time step that corresponds to that year (e.g. 600)
    #   third: arg_path_to_batch) is path to the batch results giving the current path (e.g results/)
    #   fourth: arg_demographics) is a string to show the specific demographic: WHITE, BLACK, HISPANIC, OTHER, TOTAL
    # Default arguments if nothing entered
    arg_year = int(sys.argv[1])
    arg_month = int(sys.argv[2])
    arg_path_to_batch = sys.argv[3]
    arg_demographics = sys.argv[4]
    if len(sys.argv) != 5:
        print("Err: Not enough command argument!")
    if arg_demographics != "WHITE" or arg_demographics != "BLACK" or \
            arg_demographics != "HISPANIC" or arg_demographics != 'OTHER':
        print("Err: Wrong demographics!")
    if arg_demographics != 'TOTAL':
        print("WARNING: The Pass/Fail checks are only done against total numbers:")
        print("TO BE IMPLEMENTED BASED ON DEMOGRAPHICS LATER")


    f2014 = open("HIV_rate_2014.txt", 'w')
    f2015 = open("HIV_rate_2015.txt", 'w')
    f2016 = open("HIV_rate_2016.txt", 'w')
    f2017 = open("HIV_rate_2017.txt", 'w')
    f2018 = open("HIV_rate_2018.txt", 'w')
    f2019 = open("HIV_rate_2019.txt", 'w')

    for root, dirs, files in os.walk(arg_path_to_batch):
        for file in files:

            pop_table = []

            if file.endswith('.xls') and file.__contains__("Population"):

                # Hopefully for ART is the same !!!
                run_id = extracting_id_from_file(generic, file, "-Population")

                population_file_name_with_path = os.path.join(root, file)

                print('Extracting data from Population file:', population_file_name_with_path)
                curr_pop_dataframe = pd.read_csv(population_file_name_with_path, delimiter='\t', skiprows=2)

                population_male = curr_pop_dataframe[curr_pop_dataframe.columns[11]]  # Male
                population_female = curr_pop_dataframe[curr_pop_dataframe.columns[12]]  # Female

                population_msw = curr_pop_dataframe[curr_pop_dataframe.columns[13]]  # MSW
                population_msmw = curr_pop_dataframe[curr_pop_dataframe.columns[14]]  # MSMW
                population_msm = curr_pop_dataframe[curr_pop_dataframe.columns[15]]  # MSM

                population_black = curr_pop_dataframe[curr_pop_dataframe.columns[16]]  # Black
                population_hispanic = curr_pop_dataframe[curr_pop_dataframe.columns[17]]  # Hispanic
                population_white = curr_pop_dataframe[curr_pop_dataframe.columns[18]]  # White
                population_other = curr_pop_dataframe[curr_pop_dataframe.columns[19]]  # Other

                number_of_years_after = int((len(curr_pop_dataframe) - arg_month) / 12)
                for i in range(0, number_of_years_after):
                    sum_male = np.array(population_male[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(
                        int).sum()
                    sum_female = np.array(
                        population_female[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    sum_black = np.array(
                        population_black[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    sum_hispanic = np.array(
                        population_hispanic[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    sum_white = np.array(
                        population_white[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    year = arg_year + 1
                    print(sum_male)

                    if year == 2014:
                        new_diag_table.append([run_id, sum_male, sum_female, sum_black, sum_hispanic, sum_white])
                        f2014.write(run_id + "\t" + sum_male +  "\t" + sum_female +  "\t" + sum_black +  "\t" + sum_hispanic +  "\t" + sum_white + "\n" )

            new_diag_table = []
            # This condition makes sure it only takes ARTRollout excel files
            if file.endswith('.xls') and file.__contains__("ARTRollout"):

                run_id = extracting_id_from_file(generic, file, "-ARTRollout")

                art_file_name_with_path = os.path.join(root, file)

                print('Extracting data from ARTRollout file:', art_file_name_with_path)
                curr_art_dataframe = pd.read_csv(art_file_name_with_path, delimiter='\t', skiprows=3)

                new_diagnosis_male = curr_art_dataframe[curr_art_dataframe.columns[39]]  # Male
                new_diagnosis_female = curr_art_dataframe[curr_art_dataframe.columns[40]]  # Female

                new_diagnosis_msw = curr_art_dataframe[curr_art_dataframe.columns[41]]  # MSW
                new_diagnosis_msmw = curr_art_dataframe[curr_art_dataframe.columns[42]]  # MSMW
                new_diagnosis_msm = curr_art_dataframe[curr_art_dataframe.columns[43]]  # MSM

                new_diagnosis_black = curr_art_dataframe[curr_art_dataframe.columns[44]]  # Black
                new_diagnosis_hispanic = curr_art_dataframe[curr_art_dataframe.columns[47]]  # Hispanic
                new_diagnosis_white = curr_art_dataframe[curr_art_dataframe.columns[46]]  # White
                new_diagnosis_other = curr_art_dataframe[curr_art_dataframe.columns[48]]  # Other

                number_of_years_after = int((len(curr_art_dataframe) - arg_month) / 12)
                for i in range(0, number_of_years_after):
                    sum_male = np.array(new_diagnosis_male[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(
                        int).sum()
                    sum_female = np.array(
                        new_diagnosis_female[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    sum_black = np.array(
                        new_diagnosis_black[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    sum_hispanic = np.array(
                        new_diagnosis_hispanic[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    sum_white = np.array(
                        new_diagnosis_white[arg_month + i * 12 - 4:arg_month + (i + 1) * 12 - 4]).astype(int).sum()
                    year = arg_year + 1

                    if year in [2014, 2015, 2016, 2017, 2018, 2019]:
                        new_diag_table.append([run_id, sum_male, sum_female, sum_black, sum_hispanic, sum_white])

    f2014.close()
    f2015.close()
    f2016.close()
    f2017.close()
    f2018.close()
    f2019.close()
