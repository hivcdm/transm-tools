# /usr/bin/python3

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


# MIAMI-DADE HIV rate per 100K data
# [Male, Female, Black, Hispanic, White]
hiv_rate_2014_targets = [77.8, 14.4, 89.3, 38.2, 31.5]
hiv_rate_2015_targets = [83.7, 18.2, 93.0, 44.4, 30.8]
hiv_rate_2016_targets = [78.4, 16.6, 84.2, 42.2, 29.0]
hiv_rate_2017_targets = [69.8, 16.3, 81.6, 37.4, 25.0]
hiv_rate_2018_targets = [72.7, 13.9, 77.3, 36.7, 34.5]
hiv_rate_2019_targets = [69.8, 14.3, 70.1, 38.7, 24.8]
hiv_rate_2020_targets = [49.7, 8.2, 46.8, 26.3, 20.0]
hiv_rate_2021_targets = [74.1, 11.8, 66.4, 42 , 17.9]

index_whites = 5
index_hispanics = 4
index_blacks = 3
index_females = 2
index_males = 1

if __name__ == '__main__':
    # Command arguments:
    # Variables have "arg_" prefix showing the values are taken from the command line arguments:
    #
    # ~$: python3 run-Weighter.py <arg_year> <arg_month> <arg_path_to_batch> <arg_generic_filename>
    #
    #   <arg_year>: is the year and the (e.g. 2007)
    #   <arg_month>: is the time step that corresponds to that year (e.g. 600)
    #   <arg_path_to_batch>: is path to the batch results giving the current path (e.g. results/)
    #   <arg_generic_filename>: is a string to input the generic filenames. (e.g. MIAMI_test0_)
    arg_year = int(sys.argv[1])
    arg_month = int(sys.argv[2])
    arg_path_to_batch = sys.argv[3]
    arg_generic = sys.argv[4]

    # getting the generic filename
    generic = arg_generic

    # Creating population datasets
    f_pop2014 = open("HIV_pop_2014.txt", 'w')
    f_pop2015 = open("HIV_pop_2015.txt", 'w')
    f_pop2016 = open("HIV_pop_2016.txt", 'w')
    f_pop2017 = open("HIV_pop_2017.txt", 'w')
    f_pop2018 = open("HIV_pop_2018.txt", 'w')
    f_pop2019 = open("HIV_pop_2019.txt", 'w')
    f_pop2020 = open("HIV_pop_2020.txt", 'w')
    f_pop2021 = open("HIV_pop_2021.txt", 'w')
    f_pop2022 = open("HIV_pop_2022.txt", 'w')
    f_pop2023 = open("HIV_pop_2023.txt", 'w')
    f_pop2024 = open("HIV_pop_2024.txt", 'w')
    f_pop2025 = open("HIV_pop_2025.txt", 'w')
    f_pop2026 = open("HIV_pop_2026.txt", 'w')
    f_pop2027 = open("HIV_pop_2027.txt", 'w')
    f_pop2028 = open("HIV_pop_2028.txt", 'w')
    f_pop2029 = open("HIV_pop_2029.txt", 'w')
    f_pop2030 = open("HIV_pop_2030.txt", 'w')
    f_pop2031 = open("HIV_pop_2031.txt", 'w')
    f_pop2032 = open("HIV_pop_2032.txt", 'w')



    # Creating new diagnosis datasets
    f_diag2014 = open("HIV_diag_2014.txt", 'w')
    f_diag2015 = open("HIV_diag_2015.txt", 'w')
    f_diag2016 = open("HIV_diag_2016.txt", 'w')
    f_diag2017 = open("HIV_diag_2017.txt", 'w')
    f_diag2018 = open("HIV_diag_2018.txt", 'w')
    f_diag2019 = open("HIV_diag_2019.txt", 'w')
    f_diag2020 = open("HIV_diag_2020.txt", 'w')
    f_diag2021 = open("HIV_diag_2021.txt", 'w')
    f_diag2022 = open("HIV_diag_2022.txt", 'w')
    f_diag2023 = open("HIV_diag_2023.txt", 'w')
    f_diag2024 = open("HIV_diag_2024.txt", 'w')
    f_diag2025 = open("HIV_diag_2025.txt", 'w')
    f_diag2026 = open("HIV_diag_2026.txt", 'w')
    f_diag2027 = open("HIV_diag_2027.txt", 'w')
    f_diag2028 = open("HIV_diag_2028.txt", 'w')
    f_diag2029 = open("HIV_diag_2029.txt", 'w')
    f_diag2030 = open("HIV_diag_2030.txt", 'w')
    f_diag2031 = open("HIV_diag_2031.txt", 'w')
    f_diag2032 = open("HIV_diag_2032.txt", 'w')

    # Population containers
    pop_table_2014 = []
    pop_table_2015 = []
    pop_table_2016 = []
    pop_table_2017 = []
    pop_table_2018 = []
    pop_table_2019 = []
    pop_table_2020 = []
    pop_table_2021 = []
    pop_table_2022 = []
    pop_table_2023 = []
    pop_table_2024 = []
    pop_table_2025 = []
    pop_table_2026 = []
    pop_table_2027 = []
    pop_table_2028 = []
    pop_table_2029 = []
    pop_table_2030 = []
    pop_table_2031 = []
    pop_table_2032 = []

    # New Diagnosis containers
    new_diag_table_2014 = []
    new_diag_table_2015 = []
    new_diag_table_2016 = []
    new_diag_table_2017 = []
    new_diag_table_2018 = []
    new_diag_table_2019 = []
    new_diag_table_2020 = []
    new_diag_table_2021 = []
    new_diag_table_2022 = []
    new_diag_table_2023 = []
    new_diag_table_2024 = []
    new_diag_table_2025 = []
    new_diag_table_2026 = []
    new_diag_table_2027 = []
    new_diag_table_2028 = []
    new_diag_table_2029 = []
    new_diag_table_2030 = []
    new_diag_table_2031 = []
    new_diag_table_2032 = []


    # Grab Passed ids
    passed_ids = pd.read_csv("PassedIDs_list.csv")
    passed_id_list = passed_ids["passed_id"].tolist()

    # Walking through all the results files!
    for root, dirs, files in os.walk(arg_path_to_batch):
        for file in files:

            # Finding population output files
            if file.endswith('.xls') and file.__contains__("Population"):

                # Hopefully for ART is the same ID !!!
                run_id = extracting_id_from_file(generic, file, "-Population")

                # Checking if the current file is one of the PASSED runs otherwise forget it!
                if run_id in passed_id_list:

                    population_file_name_with_path = os.path.join(root, file)

                    print('Extracting data from Population file:', population_file_name_with_path)
                    curr_pop_dataframe = pd.read_csv(population_file_name_with_path, delimiter='\t', skiprows=2)

                    population_male = curr_pop_dataframe[curr_pop_dataframe.columns[12]]  # Male
                    population_female = curr_pop_dataframe[curr_pop_dataframe.columns[11]]  # Female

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
                        december_of_i_year = arg_month + (i + 1) * 12 - 1
                        male_pop_on_december = np.array(population_male[december_of_i_year]).astype(int)
                        female_pop_on_december = np.array(population_female[december_of_i_year]).astype(int)
                        black_pop_on_december = np.array(population_black[december_of_i_year]).astype(int)
                        hispanic_pop_on_december = np.array(population_hispanic[december_of_i_year]).astype(int)
                        white_pop_on_december = np.array(population_white[december_of_i_year]).astype(int)
                        year = year + 1

                        if year in [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021 ,2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030, 2031, 2032]:
                            pop_table_year = "pop_table_" + str(year)
                            eval(pop_table_year).append([run_id, male_pop_on_december, female_pop_on_december,
                                                         black_pop_on_december, hispanic_pop_on_december,
                                                         white_pop_on_december])

                            f_popyear = "f_pop" + str(year)

                            # Writing them into a file
                            eval(f_popyear).write(str(run_id) + "\t"
                                                  + str(male_pop_on_december) + "\t"
                                                  + str(female_pop_on_december) + "\t"
                                                  + str(black_pop_on_december) + "\t"
                                                  + str(hispanic_pop_on_december) + "\t"
                                                  + str(white_pop_on_december) + "\n")

            # This condition makes sure it only takes ARTRollout Excel files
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
                        january_of_i_year = arg_month + i * 12 - 1
                        december_of_i_year = arg_month + (i + 1) * 12 - 1
                        sum_male = np.array(new_diagnosis_male[january_of_i_year:december_of_i_year]).astype(int).sum()
                        sum_female = np.array(new_diagnosis_female[january_of_i_year:december_of_i_year]).astype(
                            int).sum()
                        sum_black = np.array(new_diagnosis_black[january_of_i_year:december_of_i_year]).astype(
                            int).sum()
                        sum_hispanic = np.array(new_diagnosis_hispanic[january_of_i_year:december_of_i_year]).astype(
                            int).sum()
                        sum_white = np.array(new_diagnosis_white[january_of_i_year:december_of_i_year]).astype(
                            int).sum()
                        year = year + 1

                        if year in [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021 ,2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030, 2031, 2032]:
                            new_diag_table_year = "new_diag_table_" + str(year)
                            eval(new_diag_table_year).append(
                                [run_id, sum_male, sum_female, sum_black, sum_hispanic, sum_white])

                            f_diagyear = "f_diag" + str(year)

                            # Writing them into a file
                            eval(f_diagyear).write(str(run_id) + "\t"
                                                   + str(sum_male) + "\t"
                                                   + str(sum_female) + "\t"
                                                   + str(sum_black) + "\t"
                                                   + str(sum_hispanic) + "\t"
                                                   + str(sum_white) + "\n")

    # Closing al the population data files!
    f_pop2014.close()
    f_pop2015.close()
    f_pop2016.close()
    f_pop2017.close()
    f_pop2018.close()
    f_pop2019.close()
    f_pop2020.close()
    f_pop2021.close()
    f_pop2022.close()
    f_pop2023.close()
    f_pop2024.close()
    f_pop2025.close()
    f_pop2026.close()
    f_pop2027.close()
    f_pop2028.close()
    f_pop2029.close()
    f_pop2030.close()
    f_pop2031.close()
    f_pop2032.close()

    # Closing al the new diagnosis data files!
    f_diag2014.close()
    f_diag2015.close()
    f_diag2016.close()
    f_diag2017.close()
    f_diag2018.close()
    f_diag2019.close()
    f_diag2020.close()
    f_diag2021.close()
    f_diag2022.close()
    f_diag2023.close()
    f_diag2024.close()
    f_diag2025.close()
    f_diag2026.close()
    f_diag2027.close()
    f_diag2028.close()
    f_diag2029.close()
    f_diag2030.close()
    f_diag2031.close()
    f_diag2032.close()

    # Calculating HIV rates
    f_hiv_rate2014 = open("HIV_rate_2014.txt", 'w')
    f_hiv_rate2015 = open("HIV_rate_2015.txt", 'w')
    f_hiv_rate2016 = open("HIV_rate_2016.txt", 'w')
    f_hiv_rate2017 = open("HIV_rate_2017.txt", 'w')
    f_hiv_rate2018 = open("HIV_rate_2018.txt", 'w')
    f_hiv_rate2019 = open("HIV_rate_2019.txt", 'w')
    f_hiv_rate2020 = open("HIV_rate_2020.txt", 'w')
    f_hiv_rate2021 = open("HIV_rate_2021.txt", 'w')
    f_hiv_rate2022 = open("HIV_rate_2022.txt", 'w')
    f_hiv_rate2023 = open("HIV_rate_2023.txt", 'w')
    f_hiv_rate2024 = open("HIV_rate_2024.txt", 'w')
    f_hiv_rate2025 = open("HIV_rate_2025.txt", 'w')
    f_hiv_rate2026 = open("HIV_rate_2026.txt", 'w')
    f_hiv_rate2027 = open("HIV_rate_2027.txt", 'w')
    f_hiv_rate2028 = open("HIV_rate_2028.txt", 'w')
    f_hiv_rate2029 = open("HIV_rate_2029.txt", 'w')
    f_hiv_rate2030 = open("HIV_rate_2030.txt", 'w')
    f_hiv_rate2031 = open("HIV_rate_2031.txt", 'w')
    f_hiv_rate2032 = open("HIV_rate_2032.txt", 'w')

    # HIV rates containers
    hiv_rate_2014 = []
    hiv_rate_2015 = []
    hiv_rate_2016 = []
    hiv_rate_2017 = []
    hiv_rate_2018 = []
    hiv_rate_2019 = []
    hiv_rate_2020 = []
    hiv_rate_2021 = []
    hiv_rate_2022 = []
    hiv_rate_2023 = []
    hiv_rate_2024 = []
    hiv_rate_2025 = []
    hiv_rate_2026 = []
    hiv_rate_2027 = []
    hiv_rate_2028 = []
    hiv_rate_2029 = []
    hiv_rate_2030 = []
    hiv_rate_2031 = []
    hiv_rate_2032 = []

    run_ids = []

    # Calculating HIV+ rates by year
    for year in [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021 ,2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030, 2031, 2032]:
        for i in eval('new_diag_table_' + str(year)):
            for j in eval('pop_table_' + str(year)):
                if i[0] == j[0]:
                    run_id = i[0]
                    hiv_rate_male = (i[1] / j[1]) * 100000
                    hiv_rate_female = (i[2] / j[2]) * 100000
                    hiv_rate_black = (i[3] / j[3]) * 100000
                    hiv_rate_hispanic = (i[4] / j[4]) * 100000
                    hiv_rate_white = (i[5] / j[5]) * 100000
                    eval('hiv_rate_' + str(year)).append(
                        [run_id, hiv_rate_male, hiv_rate_female, hiv_rate_black, hiv_rate_hispanic,
                         hiv_rate_white])

                    run_ids.append(run_id)

                    # Writing them into a file
                    eval('f_hiv_rate' + str(year)).write(str(run_id) + "\t"
                                                         + str(hiv_rate_male) + "\t"
                                                         + str(hiv_rate_female) + "\t"
                                                         + str(hiv_rate_black) + "\t"
                                                         + str(hiv_rate_hispanic) + "\t"
                                                         + str(hiv_rate_white) + "\n")

    f_hiv_rate2014.close()
    f_hiv_rate2015.close()
    f_hiv_rate2016.close()
    f_hiv_rate2017.close()
    f_hiv_rate2018.close()
    f_hiv_rate2019.close()
    f_hiv_rate2020.close()
    f_hiv_rate2021.close()
    f_hiv_rate2022.close()
    f_hiv_rate2023.close()
    f_hiv_rate2024.close()
    f_hiv_rate2025.close()
    f_hiv_rate2026.close()
    f_hiv_rate2027.close()
    f_hiv_rate2028.close()
    f_hiv_rate2029.close()
    f_hiv_rate2030.close()
    f_hiv_rate2031.close()
    f_hiv_rate2032.close()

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

    # Storing HIV+ rates by demographics
    run_ids = run_ids[0:int(len(run_ids)/19)] # Because the run_ids collects for each year (has to be fixed)
    for i in range(0, len(run_ids)):
        for demographic in ['males', 'females', 'blacks', 'hispanics', 'whites']:
            if (hiv_rate_2014[i][0] == hiv_rate_2015[i][0] == hiv_rate_2016[i][0] == hiv_rate_2017[i][0] ==
                    hiv_rate_2018[i][0] == hiv_rate_2019[i][0] == hiv_rate_2020[i][0] == hiv_rate_2021[i][0]):
                index_demographic = int(eval('index_' + demographic))
                observed_targets = [hiv_rate_2014_targets[index_demographic - 1],
                                    hiv_rate_2015_targets[index_demographic - 1],
                                    hiv_rate_2016_targets[index_demographic - 1],
                                    hiv_rate_2017_targets[index_demographic - 1],
                                    hiv_rate_2018_targets[index_demographic - 1],
                                    hiv_rate_2019_targets[index_demographic - 1],
                                    hiv_rate_2020_targets[index_demographic - 1],
                                    hiv_rate_2021_targets[index_demographic - 1]]
                simulated_predicts = [hiv_rate_2014[i][index_demographic], hiv_rate_2015[i][index_demographic],
                                      hiv_rate_2016[i][index_demographic],
                                      hiv_rate_2017[i][index_demographic], hiv_rate_2018[i][index_demographic],
                                      hiv_rate_2019[i][index_demographic],
                                      hiv_rate_2020[i][index_demographic],
                                      hiv_rate_2021[i][index_demographic]]
                ss_res = np.sum((np.array(simulated_predicts) - np.array(observed_targets)) ** 2)
                ss_tot = np.sum((np.array(simulated_predicts) - np.mean(simulated_predicts)) ** 2)
                r_squared = 1.0 - ss_res / ss_tot

                eval('hiv_rate_' + demographic).append([run_ids[i],
                                                        hiv_rate_2014[i][index_demographic],
                                                        hiv_rate_2015[i][index_demographic],
                                                        hiv_rate_2016[i][index_demographic],
                                                        hiv_rate_2017[i][index_demographic],
                                                        hiv_rate_2018[i][index_demographic],
                                                        hiv_rate_2019[i][index_demographic],
                                                        hiv_rate_2020[i][index_demographic],
                                                        hiv_rate_2021[i][index_demographic],
                                                        r_squared])

                # Writing them into a file
                eval('f_hiv_rate_' + demographic).write(str(run_ids[i]) + "\t"
                                                        + str(hiv_rate_2014[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2015[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2016[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2017[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2018[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2019[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2020[i][index_demographic]) + "\t"
                                                        + str(hiv_rate_2021[i][index_demographic]) + "\t"
                                                        + str(r_squared) + "\n")

    # Calculating the aggregated R-suqred (average and all demographics considered)
    f_hiv_rate_weight = open("HIV_rate_all_weights.txt", 'w')

    average_weights = []
    total_weights = []

    for i in range(0, len(run_ids)):
        all_observed_targets = []
        all_simulated_predicted = []
        if (hiv_rate_males[i][0] == hiv_rate_females[i][0] == hiv_rate_blacks[i][0] == hiv_rate_hispanics[i][0] ==
                hiv_rate_whites[i][0] == run_ids[i]):

            all_simulated_predicted = hiv_rate_males[i][1:9] + hiv_rate_females[i][1:9] + hiv_rate_blacks[i][1:9] + \
                                      hiv_rate_hispanics[i][1:9] + hiv_rate_whites[i][1:9]
            for demographic in ['males', 'females', 'blacks', 'hispanics', 'whites']:
                for year in [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021]:
                    all_observed_targets.append(eval('hiv_rate_'+str(year)+'_targets')[eval('index_'+demographic)-1])

            ss_res = np.sum((np.array(all_simulated_predicted) - np.array(all_observed_targets)) ** 2)
            ss_tot = np.sum((np.array(all_simulated_predicted) - np.mean(all_simulated_predicted)) ** 2)
            r_squared = 1.0 - ss_res / ss_tot

            f_hiv_rate_weight.write(str(run_ids[i]) + "\t" +
                                    str(np.mean([hiv_rate_males[i][9], hiv_rate_females[i][9], hiv_rate_blacks[i][9],
                                                 hiv_rate_hispanics[i][9], hiv_rate_whites[i][9]])) + "\t" +
                                    str(r_squared) + "\n")

    # Plotting observed against all of predicted runs
    def plotting(hiv_rate, demographic, color):
        index = eval('index_' + demographic)
        plt.xlabel('Year')
        plt.ylabel('HIV+ Rate (per 10K)')
        plt.xlim([2013, 2022])
        plt.ylim([0, 100])
        for i in range(0, len(run_ids)):
            plt.plot([2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021], eval('hiv_rate_' + str(demographic))[i][1:9],
                     color=color, alpha=0.1)
            plt.plot([2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021],
                     [hiv_rate_2014_targets[index - 1],
                      hiv_rate_2015_targets[index - 1],
                      hiv_rate_2016_targets[index - 1],
                      hiv_rate_2017_targets[index - 1],
                      hiv_rate_2018_targets[index - 1],
                      hiv_rate_2019_targets[index - 1],
                      hiv_rate_2020_targets[index - 1],
                      hiv_rate_2021_targets[index - 1]],
            color=color, marker='o', linewidth=5, markersize=8, markerfacecolor="yellow", markeredgewidth=2)

        plt.savefig(demographic + '.png')
        plt.close()

    plotting(hiv_rate_males, 'males', 'blue')
    plotting(hiv_rate_females, 'females', 'coral')
    plotting(hiv_rate_blacks, 'blacks', 'green')
    plotting(hiv_rate_hispanics, 'hispanics', 'purple')
    plotting(hiv_rate_whites, 'whites', 'orange')
