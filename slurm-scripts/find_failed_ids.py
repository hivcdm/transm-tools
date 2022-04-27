#!usr/local/python3

import os

def find_missing(lst):
    return [i for x, y in zip(lst, lst[1:]) for i in range(x + 1, y) if y - x > 1]

if __name__ == '__main__':

    file_list = []
    run_ids = []

    for filename in os.listdir("./"):
        if filename.endswith(".out"):
            file_list.append(filename)
            run_ids.append(int(filename.split('_')[-1].replace('.out', '')))
            continue
        else:
            continue

    # Sorting the sequence of rub IDs
    run_ids.sort()

    missed_run_ids = find_missing(run_ids)
    print(*missed_run_ids, sep=",")
