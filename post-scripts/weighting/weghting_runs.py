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

# MIAMI-DADE HIV rate per 100K data
# [Male, Female, Black, Hispanic, White]
hiv_rate_2014_targets = [77.92, 14.59, 79.04, 40.05, 31.98]
hiv_rate_2015_targets = [83.73, 18.22, 81.40, 46.70, 30.81]
hiv_rate_2016_targets = [78.36, 16.61, 73.84, 44.17, 29.31]
hiv_rate_2017_targets = [70.11, 16.35, 71.67, 39.31, 25.50]
hiv_rate_2018_targets = [73.01, 13.86, 68.08, 38.75, 33.95]
hiv_rate_2019_targets = [70.44, 14.62, 61.63, 40.86, 27.12]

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

    f_pop2014 = open("HIV_pop_2014.txt", 'w')
    f_pop2015 = open("HIV_pop_2015.txt", 'w')
    f_pop2016 = open("HIV_pop_2016.txt", 'w')
    f_pop2017 = open("HIV_pop_2017.txt", 'w')
    f_pop2018 = open("HIV_pop_2018.txt", 'w')
    f_pop2019 = open("HIV_pop_2019.txt", 'w')

    f_diag2014 = open("HIV_diag_2014.txt", 'w')
    f_diag2015 = open("HIV_diag_2015.txt", 'w')
    f_diag2016 = open("HIV_diag_2016.txt", 'w')
    f_diag2017 = open("HIV_diag_2017.txt", 'w')
    f_diag2018 = open("HIV_diag_2018.txt", 'w')
    f_diag2019 = open("HIV_diag_2019.txt", 'w')

    pop_table_2014 = []
    pop_table_2015 = []
    pop_table_2016 = []
    pop_table_2017 = []
    pop_table_2018 = []
    pop_table_2019 = []

    new_diag_table_2014 = []
    new_diag_table_2015 = []
    new_diag_table_2016 = []
    new_diag_table_2017 = []
    new_diag_table_2018 = []
    new_diag_table_2019 = []

    # Grab Passed ids
    passed_ids = pd.read_csv("PassedIDs_list.csv")
    passed_id_list = passed_ids["passed_id"].tolist()

    for root, dirs, files in os.walk(arg_path_to_batch):
        for file in files:

            if file.endswith('.xls') and file.__contains__("Population"):

                # Hopefully for ART is the same !!!
                run_id = extracting_id_from_file(generic, file, "-Population")

                if run_id in passed_id_list:

                    population_file_name_with_path = os.path.join(root, file)

                    print('Extracting data from Population file:', population_file_name_with_path)
                    curr_pop_dataframe = pd.read_csv(population_file_name_with_path, delimiter='\t', skiprows=2)

                    population_male = curr_pop_dataframe[curr_pop_dataframe.columns[11]]  # Male
                    population_female = curr_pop_dataframe[curr_pop_dataframe.columns[12]]  # Female

                    population_msw = curr_pop_dataframe[curr_pop_dataframe.columns[13]]  # MSW
                    population_msmw = curr_pop_dataframe[curr_pop_dataframe.columns[14]]  # MSMW
                    population_msm = curr_pop_dataframe[curr_pop_dataframe.columns[15]]  # MSM

                    population_black = curr_pop_dataframe[curr_pop_dataframe.columns[16]]  # Black
                    population_hispanic = curr_pop_dataframe[curr_pop_dataframe.columns[19]]  # Hispanic
                    population_white = curr_pop_dataframe[curr_pop_dataframe.columns[18]]  # White
                    population_other = curr_pop_dataframe[curr_pop_dataframe.columns[20]]  # Other

                    number_of_years_after = int((len(curr_pop_dataframe) - arg_month) / 12)
                    year = arg_year
                    for i in range(0, number_of_years_after):
                        december_of_i_year = arg_month + (i + 1) * 12 - 4
                        male_pop_on_december = np.array(population_male[december_of_i_year]).astype(int)
                        female_pop_on_december = np.array(population_female[december_of_i_year]).astype(int)
                        black_pop_on_december = np.array(population_black[december_of_i_year]).astype(int)
                        hispanic_pop_on_december = np.array(population_hispanic[december_of_i_year]).astype(int)
                        white_pop_on_december = np.array(population_white[december_of_i_year]).astype(int)
                        year = year + 1

                        # If it's year 2014 record it!
                        if year == 2014:
                            # Creating a table of all populations
                            pop_table_2014.append([run_id, male_pop_on_december, female_pop_on_december,
                                                   black_pop_on_december, hispanic_pop_on_december, white_pop_on_december])
                            # Writing them into a file
                            f_pop2014.write(str(run_id) + "\t"
                                            + str(male_pop_on_december) + "\t"
                                            + str(female_pop_on_december) + "\t"
                                            + str(black_pop_on_december) + "\t"
                                            + str(hispanic_pop_on_december) + "\t"
                                            + str(white_pop_on_december) + "\n")

                        if year == 2015:
                            # Creating a table of all populations
                            pop_table_2015.append([run_id, male_pop_on_december, female_pop_on_december,
                                                   black_pop_on_december, hispanic_pop_on_december, white_pop_on_december])
                            # Writing them into a file
                            f_pop2015.write(str(run_id) + "\t"
                                            + str(male_pop_on_december) + "\t"
                                            + str(female_pop_on_december) + "\t"
                                            + str(black_pop_on_december) + "\t"
                                            + str(hispanic_pop_on_december) + "\t"
                                            + str(white_pop_on_december) + "\n")
                        if year == 2016:
                            # Creating a table of all populations
                            pop_table_2016.append([run_id, male_pop_on_december, female_pop_on_december,
                                                   black_pop_on_december, hispanic_pop_on_december, white_pop_on_december])
                            # Writing them into a file
                            f_pop2016.write(str(run_id) + "\t"
                                            + str(male_pop_on_december) + "\t"
                                            + str(female_pop_on_december) + "\t"
                                            + str(black_pop_on_december) + "\t"
                                            + str(hispanic_pop_on_december) + "\t"
                                            + str(white_pop_on_december) + "\n")

                        if year == 2017:
                            # Creating a table of all populations
                            pop_table_2017.append([run_id, male_pop_on_december, female_pop_on_december,
                                                   black_pop_on_december, hispanic_pop_on_december, white_pop_on_december])
                            # Writing them into a file
                            f_pop2017.write(str(run_id) + "\t"
                                            + str(male_pop_on_december) + "\t"
                                            + str(female_pop_on_december) + "\t"
                                            + str(black_pop_on_december) + "\t"
                                            + str(hispanic_pop_on_december) + "\t"
                                            + str(white_pop_on_december) + "\n")

                        if year == 2018:
                            # Creating a table of all populations
                            pop_table_2018.append([run_id, male_pop_on_december, female_pop_on_december,
                                                   black_pop_on_december, hispanic_pop_on_december, white_pop_on_december])
                            # Writing them into a file
                            f_pop2018.write(str(run_id) + "\t"
                                            + str(male_pop_on_december) + "\t"
                                            + str(female_pop_on_december) + "\t"
                                            + str(black_pop_on_december) + "\t"
                                            + str(hispanic_pop_on_december) + "\t"
                                            + str(white_pop_on_december) + "\n")

                        if year == 2019:
                            # Creating a table of all populations
                            pop_table_2019.append([run_id, male_pop_on_december, female_pop_on_december,
                                                   black_pop_on_december, hispanic_pop_on_december, white_pop_on_december])
                            # Writing them into a file
                            f_pop2019.write(str(run_id) + "\t"
                                            + str(male_pop_on_december) + "\t"
                                            + str(female_pop_on_december) + "\t"
                                            + str(black_pop_on_december) + "\t"
                                            + str(hispanic_pop_on_december) + "\t"
                                            + str(white_pop_on_december) + "\n")

            # This condition makes sure it only takes ARTRollout excel files
            if file.endswith('.xls') and file.__contains__("ARTRollout"):

                run_id = extracting_id_from_file(generic, file, "-ARTRollout")

                if run_id in passed_id_list:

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
                    year = arg_year
                    for i in range(0, number_of_years_after):
                        january_of_i_year = arg_month + i * 12 - 4
                        december_of_i_year = arg_month + (i + 1) * 12 - 4
                        sum_male = np.array(new_diagnosis_male[january_of_i_year:december_of_i_year]).astype(int).sum()
                        sum_female = np.array(new_diagnosis_female[january_of_i_year:december_of_i_year]).astype(int).sum()
                        sum_black = np.array(new_diagnosis_black[january_of_i_year:december_of_i_year]).astype(int).sum()
                        sum_hispanic = np.array(new_diagnosis_hispanic[january_of_i_year:december_of_i_year]).astype(
                            int).sum()
                        sum_white = np.array(new_diagnosis_white[january_of_i_year:december_of_i_year]).astype(int).sum()
                        year = year + 1

                        # If it's year 2014 record it!
                        if year == 2014:
                            # Creating a table of all populations
                            new_diag_table_2014.append([run_id, sum_male, sum_female,
                                                        sum_black, sum_hispanic, sum_white])
                            # Writing them into a file
                            f_diag2014.write(str(run_id) + "\t"
                                             + str(sum_male) + "\t"
                                             + str(sum_female) + "\t"
                                             + str(sum_black) + "\t"
                                             + str(sum_hispanic) + "\t"
                                             + str(sum_white) + "\n")

                        if year == 2015:
                            # Creating a table of all populations
                            new_diag_table_2015.append([run_id, sum_male, sum_female,
                                                        sum_black, sum_hispanic, sum_white])
                            # Writing them into a file
                            f_diag2015.write(str(run_id) + "\t"
                                             + str(sum_male) + "\t"
                                             + str(sum_female) + "\t"
                                             + str(sum_black) + "\t"
                                             + str(sum_hispanic) + "\t"
                                             + str(sum_white) + "\n")

                        if year == 2016:
                            # Creating a table of all populations
                            new_diag_table_2016.append([run_id, sum_male, sum_female,
                                                        sum_black, sum_hispanic, sum_white])
                            # Writing them into a file
                            f_diag2016.write(str(run_id) + "\t"
                                             + str(sum_male) + "\t"
                                             + str(sum_female) + "\t"
                                             + str(sum_black) + "\t"
                                             + str(sum_hispanic) + "\t"
                                             + str(sum_white) + "\n")

                        if year == 2017:
                            # Creating a table of all populations
                            new_diag_table_2017.append([run_id, sum_male, sum_female,
                                                        sum_black, sum_hispanic, sum_white])
                            # Writing them into a file
                            f_diag2017.write(str(run_id) + "\t"
                                             + str(sum_male) + "\t"
                                             + str(sum_female) + "\t"
                                             + str(sum_black) + "\t"
                                             + str(sum_hispanic) + "\t"
                                             + str(sum_white) + "\n")

                        if year == 2018:
                            # Creating a table of all populations
                            new_diag_table_2018.append([run_id, sum_male, sum_female,
                                                        sum_black, sum_hispanic, sum_white])
                            # Writing them into a file
                            f_diag2018.write(str(run_id) + "\t"
                                             + str(sum_male) + "\t"
                                             + str(sum_female) + "\t"
                                             + str(sum_black) + "\t"
                                             + str(sum_hispanic) + "\t"
                                             + str(sum_white) + "\n")

                        if year == 2019:
                            # Creating a table of all populations
                            new_diag_table_2019.append([run_id, sum_male, sum_female,
                                                        sum_black, sum_hispanic, sum_white])
                            # Writing them into a file
                            f_diag2019.write(str(run_id) + "\t"
                                             + str(sum_male) + "\t"
                                             + str(sum_female) + "\t"
                                             + str(sum_black) + "\t"
                                             + str(sum_hispanic) + "\t"
                                             + str(sum_white) + "\n")

    # Calculating HIV rates
    f_hiv_rate2014 = open("HIV_rate_2014.txt", 'w')
    f_hiv_rate2015 = open("HIV_rate_2015.txt", 'w')
    f_hiv_rate2016 = open("HIV_rate_2016.txt", 'w')
    f_hiv_rate2017 = open("HIV_rate_2017.txt", 'w')
    f_hiv_rate2018 = open("HIV_rate_2018.txt", 'w')
    f_hiv_rate2019 = open("HIV_rate_2019.txt", 'w')

    hiv_rate_2014 = []
    hiv_rate_2015 = []
    hiv_rate_2016 = []
    hiv_rate_2017 = []
    hiv_rate_2018 = []
    hiv_rate_2019 = []

    run_ids = []

    # assert(len(new_diag_table_2014) == len(pop_table_2014))
    for i in new_diag_table_2014:
        for j in pop_table_2014:
            if i[0] == j[0]:
                run_id = i[0]
                hiv_rate_male = (i[1] / j[1]) * 100000
                hiv_rate_female = (i[2] / j[2]) * 100000
                hiv_rate_black = (i[3] / j[3]) * 100000
                hiv_rate_hispanic = (i[4] / j[4]) * 100000
                hiv_rate_white = (i[5] / j[5]) * 100000
                hiv_rate_2014.append([run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                                      hiv_rate_white])

                run_ids.append(run_id)

                # Writing them into a file
                f_hiv_rate2014.write(str(run_id) + "\t"
                                     + str(hiv_rate_male) + "\t"
                                     + str(hiv_rate_female) + "\t"
                                     + str(hiv_rate_black) + "\t"
                                     + str(hiv_rate_hispanic) + "\t"
                                     + str(hiv_rate_white) + "\n")
    for i in new_diag_table_2015:
        for j in pop_table_2015:
            if i[0] == j[0]:
                run_id = i[0]
                hiv_rate_male = (i[1] / j[1]) * 100000
                hiv_rate_female = (i[2] / j[2]) * 100000
                hiv_rate_black = (i[3] / j[3]) * 100000
                hiv_rate_hispanic = (i[4] / j[4]) * 100000
                hiv_rate_white = (i[5] / j[5]) * 100000
                hiv_rate_2015.append([run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                                      hiv_rate_white])

                # Writing them into a file
                f_hiv_rate2015.write(str(run_id) + "\t"
                                     + str(hiv_rate_male) + "\t"
                                     + str(hiv_rate_female) + "\t"
                                     + str(hiv_rate_black) + "\t"
                                     + str(hiv_rate_hispanic) + "\t"
                                     + str(hiv_rate_white) + "\n")

    for i in new_diag_table_2016:
        for j in pop_table_2016:
            if i[0] == j[0]:
                run_id = i[0]
                hiv_rate_male = (i[1] / j[1]) * 100000
                hiv_rate_female = (i[2] / j[2]) * 100000
                hiv_rate_black = (i[3] / j[3]) * 100000
                hiv_rate_hispanic = (i[4] / j[4]) * 100000
                hiv_rate_white = (i[5] / j[5]) * 100000
                hiv_rate_2016.append([run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                                      hiv_rate_white])

                # Writing them into a file
                f_hiv_rate2016.write(str(run_id) + "\t"
                                     + str(hiv_rate_male) + "\t"
                                     + str(hiv_rate_female) + "\t"
                                     + str(hiv_rate_black) + "\t"
                                     + str(hiv_rate_hispanic) + "\t"
                                     + str(hiv_rate_white) + "\n")

    for i in new_diag_table_2017:
        for j in pop_table_2017:
            if i[0] == j[0]:
                run_id = i[0]
                hiv_rate_male = (i[1] / j[1]) * 100000
                hiv_rate_female = (i[2] / j[2]) * 100000
                hiv_rate_black = (i[3] / j[3]) * 100000
                hiv_rate_hispanic = (i[4] / j[4]) * 100000
                hiv_rate_white = (i[5] / j[5]) * 100000
                hiv_rate_2017.append([run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                                      hiv_rate_white])

                # Writing them into a file
                f_hiv_rate2017.write(str(run_id) + "\t"
                                     + str(hiv_rate_male) + "\t"
                                     + str(hiv_rate_female) + "\t"
                                     + str(hiv_rate_black) + "\t"
                                     + str(hiv_rate_hispanic) + "\t"
                                     + str(hiv_rate_white) + "\n")

    for i in new_diag_table_2018:
        for j in pop_table_2018:
            if i[0] == j[0]:
                run_id = i[0]
                hiv_rate_male = (i[1] / j[1]) * 100000
                hiv_rate_female = (i[2] / j[2]) * 100000
                hiv_rate_black = (i[3] / j[3]) * 100000
                hiv_rate_hispanic = (i[4] / j[4]) * 100000
                hiv_rate_white = (i[5] / j[5]) * 100000
                hiv_rate_2018.append([run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                                      hiv_rate_white])

                # Writing them into a file
                f_hiv_rate2018.write(str(run_id) + "\t"
                                     + str(hiv_rate_male) + "\t"
                                     + str(hiv_rate_female) + "\t"
                                     + str(hiv_rate_black) + "\t"
                                     + str(hiv_rate_hispanic) + "\t"
                                     + str(hiv_rate_white) + "\n")

    for i in new_diag_table_2019:
        for j in pop_table_2019:
            if i[0] == j[0]:
                run_id = i[0]
                hiv_rate_male = (i[1] / j[1]) * 100000
                hiv_rate_female = (i[2] / j[2]) * 100000
                hiv_rate_black = (i[3] / j[3]) * 100000
                hiv_rate_hispanic = (i[4] / j[4]) * 100000
                hiv_rate_white = (i[5] / j[5]) * 100000
                hiv_rate_2019.append([run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                                      hiv_rate_white])

                # Writing them into a file
                f_hiv_rate2019.write(str(run_id) + "\t"
                                     + str(hiv_rate_male) + "\t"
                                     + str(hiv_rate_female) + "\t"
                                     + str(hiv_rate_black) + "\t"
                                     + str(hiv_rate_hispanic) + "\t"
                                     + str(hiv_rate_white) + "\n")
    f_pop2014.close()
    f_pop2015.close()
    f_pop2016.close()
    f_pop2017.close()
    f_pop2018.close()
    f_pop2019.close()

    f_diag2014.close()
    f_diag2015.close()
    f_diag2016.close()
    f_diag2017.close()
    f_diag2018.close()
    f_diag2019.close()

    f_hiv_rate_males = open("HIV_rate_males.txt", 'w')
    f_hiv_rate_females = open("HIV_rate_females.txt", 'w')
    f_hiv_rate_blacks = open("HIV_rate_blacks.txt", 'w')
    f_hiv_rate_hispanics = open("HIV_rate_hispanics.txt", 'w')
    f_hiv_rate_whites = open("HIV_rate_whites.txt", 'w')

    hiv_rate_males = []
    hiv_rate_females = []
    hiv_rate_whites = []
    hiv_rate_blacks = []
    hiv_rate_hispanics = []

    for i in range(0, len(run_ids)):
        if (hiv_rate_2014[i][0] == hiv_rate_2015[i][0] == hiv_rate_2016[i][0] == hiv_rate_2017[i][0] ==
                hiv_rate_2018[i][0]
                == hiv_rate_2018[i][0] == hiv_rate_2019[i][0] == run_ids[i]):
            weight = np.sqrt((hiv_rate_2014[i][5] - hiv_rate_2014_targets[4]) ** 2 + \
                             (hiv_rate_2015[i][5] - hiv_rate_2015_targets[4]) ** 2 + \
                             (hiv_rate_2016[i][5] - hiv_rate_2016_targets[4]) ** 2 + \
                             (hiv_rate_2017[i][5] - hiv_rate_2017_targets[4]) ** 2 + \
                             (hiv_rate_2018[i][5] - hiv_rate_2018_targets[4]) ** 2 + \
                             (hiv_rate_2019[i][5] - hiv_rate_2019_targets[4]) ** 2) / \
                     (hiv_rate_2014_targets[4] ** 2 + hiv_rate_2015_targets[4] ** 2 + hiv_rate_2016_targets[4] ** 2 +
                      hiv_rate_2017_targets[4] ** 2 + hiv_rate_2018_targets[4] ** 2 + hiv_rate_2019_targets[4])

            hiv_rate_whites.append(
                [run_ids[i], hiv_rate_2014[i][5], hiv_rate_2015[i][5], hiv_rate_2016[i][5], hiv_rate_2017[i][5]
                    , hiv_rate_2018[i][5], hiv_rate_2019[i][5], weight])

            # Writing them into a file
            f_hiv_rate_whites.write(str(run_ids[i]) + "\t"
                                    + str(hiv_rate_2014[i][5]) + "\t"
                                    + str(hiv_rate_2015[i][5]) + "\t"
                                    + str(hiv_rate_2016[i][5]) + "\t"
                                    + str(hiv_rate_2017[i][5]) + "\t"
                                    + str(hiv_rate_2018[i][5]) + "\t"
                                    + str(hiv_rate_2019[i][5]) + "\t"
                                                                 +str(weight) + "\n")

            weight = np.sqrt((hiv_rate_2014[i][4] - hiv_rate_2014_targets[3]) ** 2 + \
                             (hiv_rate_2015[i][4] - hiv_rate_2015_targets[3]) ** 2 + \
                             (hiv_rate_2016[i][4] - hiv_rate_2016_targets[3]) ** 2 + \
                             (hiv_rate_2017[i][4] - hiv_rate_2017_targets[3]) ** 2 + \
                             (hiv_rate_2018[i][4] - hiv_rate_2018_targets[3]) ** 2 + \
                             (hiv_rate_2019[i][4] - hiv_rate_2019_targets[3]) ** 2) / \
                     (hiv_rate_2014_targets[3] ** 2 + hiv_rate_2015_targets[3] ** 2 + hiv_rate_2016_targets[3] ** 2 +
                      hiv_rate_2017_targets[3] ** 2 + hiv_rate_2018_targets[3] ** 2 + hiv_rate_2019_targets[3])

            hiv_rate_hispanics.append(
                [run_ids[i], hiv_rate_2014[i][4], hiv_rate_2015[i][4], hiv_rate_2016[i][4], hiv_rate_2017[i][4]
                    , hiv_rate_2018[i][4], hiv_rate_2019[i][4], weight])

            # Writing them into a file
            f_hiv_rate_hispanics.write(str(run_ids[i]) + "\t"
                                    + str(hiv_rate_2014[i][4]) + "\t"
                                    + str(hiv_rate_2015[i][4]) + "\t"
                                    + str(hiv_rate_2016[i][4]) + "\t"
                                    + str(hiv_rate_2017[i][4]) + "\t"
                                    + str(hiv_rate_2018[i][4]) + "\t"
                                    + str(hiv_rate_2019[i][4]) + "\t"
                                                                 +str(weight) + "\n")


            weight = np.sqrt((hiv_rate_2014[i][3]-hiv_rate_2014_targets[2])**2 + \
                     (hiv_rate_2015[i][3]-hiv_rate_2015_targets[2])**2 + \
                     (hiv_rate_2016[i][3]-hiv_rate_2016_targets[2])**2 + \
                     (hiv_rate_2017[i][3]-hiv_rate_2017_targets[2])**2 + \
                     (hiv_rate_2018[i][3]-hiv_rate_2018_targets[2])**2 + \
                     (hiv_rate_2019[i][3]-hiv_rate_2019_targets[2])**2) /\
                     (hiv_rate_2014_targets[2]**2 + hiv_rate_2015_targets[2]**2 + hiv_rate_2016_targets[2]**2 +
                    hiv_rate_2017_targets[2]**2 + hiv_rate_2018_targets[2]**2 + hiv_rate_2019_targets[2])

            hiv_rate_blacks.append(
                [run_ids[i], hiv_rate_2014[i][3], hiv_rate_2015[i][3], hiv_rate_2016[i][3], hiv_rate_2017[i][3]
                    , hiv_rate_2018[i][3], hiv_rate_2019[i][3], weight])

            # Writing them into a file
            f_hiv_rate_blacks.write(str(run_ids[i]) + "\t"
                                       + str(hiv_rate_2014[i][3]) + "\t"
                                       + str(hiv_rate_2015[i][3]) + "\t"
                                       + str(hiv_rate_2016[i][3]) + "\t"
                                       + str(hiv_rate_2017[i][3]) + "\t"
                                       + str(hiv_rate_2018[i][3]) + "\t"
                                       + str(hiv_rate_2019[i][3]) + "\t"
                                     + str(weight) + "\n")

            weight = np.sqrt((hiv_rate_2014[i][2]-hiv_rate_2014_targets[1])**2 + \
                     (hiv_rate_2015[i][2]-hiv_rate_2015_targets[1])**2 + \
                     (hiv_rate_2016[i][2]-hiv_rate_2016_targets[1])**2 + \
                     (hiv_rate_2017[i][2]-hiv_rate_2017_targets[1])**2 + \
                     (hiv_rate_2018[i][2]-hiv_rate_2018_targets[1])**2 + \
                     (hiv_rate_2019[i][2]-hiv_rate_2019_targets[1])**2) /\
                     (hiv_rate_2014_targets[1]**2 + hiv_rate_2015_targets[1]**2 + hiv_rate_2016_targets[1]**2 +
                    hiv_rate_2017_targets[1]**2 + hiv_rate_2018_targets[1]**2 + hiv_rate_2019_targets[1])

            hiv_rate_females.append(
                [run_ids[i], hiv_rate_2014[i][2], hiv_rate_2015[i][2], hiv_rate_2016[i][2], hiv_rate_2017[i][2]
                    , hiv_rate_2018[i][2], hiv_rate_2019[i][2], weight])

            # Writing them into a file
            f_hiv_rate_females.write(str(run_ids[i]) + "\t"
                                     + str(hiv_rate_2014[i][2]) + "\t"
                                     + str(hiv_rate_2015[i][2]) + "\t"
                                     + str(hiv_rate_2016[i][2]) + "\t"
                                     + str(hiv_rate_2017[i][2]) + "\t"
                                     + str(hiv_rate_2018[i][2]) + "\t"
                                     + str(hiv_rate_2019[i][2]) + "\t"
                                     + str(weight) + "\n")

            weight = np.sqrt((hiv_rate_2014[i][1]-hiv_rate_2014_targets[0])**2 + \
                     (hiv_rate_2015[i][1]-hiv_rate_2015_targets[0])**2 + \
                     (hiv_rate_2016[i][1]-hiv_rate_2016_targets[0])**2 + \
                     (hiv_rate_2017[i][1]-hiv_rate_2017_targets[0])**2 + \
                     (hiv_rate_2018[i][1]-hiv_rate_2018_targets[0])**2 + \
                     (hiv_rate_2019[i][1]-hiv_rate_2019_targets[0])**2) /\
                     (hiv_rate_2014_targets[0]**2 + hiv_rate_2015_targets[0]**2 + hiv_rate_2016_targets[0]**2 +
                    hiv_rate_2017_targets[0]**2 + hiv_rate_2018_targets[0]**2 + hiv_rate_2019_targets[0])

            hiv_rate_males.append(
                [run_ids[i], hiv_rate_2014[i][1], hiv_rate_2015[i][1], hiv_rate_2016[i][1], hiv_rate_2017[i][1]
                    , hiv_rate_2018[i][1], hiv_rate_2019[i][1], weight])

            # Writing them into a file
            f_hiv_rate_males.write(str(run_ids[i]) + "\t"
                                   + str(hiv_rate_2014[i][1]) + "\t"
                                   + str(hiv_rate_2015[i][1]) + "\t"
                                   + str(hiv_rate_2016[i][1]) + "\t"
                                   + str(hiv_rate_2017[i][1]) + "\t"
                                   + str(hiv_rate_2018[i][1]) + "\t"
                                   + str(hiv_rate_2019[i][1]) + "\t"
                                   + str(weight) + "\n")

    f_hiv_rate_weight = open("HIV_rate_all_weights.txt", 'w')

    average_weights = []
    for i in range(0, len(run_ids)):
        if (hiv_rate_males[i][0] == hiv_rate_females[i][0] == hiv_rate_blacks[i][0] == hiv_rate_hispanics[i][0] ==
                hiv_rate_whites[i][0] == run_ids[i]):
            f_hiv_rate_weight.write(str(run_ids[i]) + "\t" +
                                    str(0.2*(hiv_rate_males[i][7]+hiv_rate_females[i][7]+
                                             hiv_rate_blacks[i][7]+hiv_rate_hispanics[i][7]+hiv_rate_whites[i][7] )) + "\n")
