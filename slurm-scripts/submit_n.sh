#!/usr/bin/bash

let "end=${1}/10-1"
echo "Number of submissions:" ${end}

for i in $(eval echo {0..$end});
do
  	let "first=$i*10";
        let "second=$i*10+9";
        echo "Submitting" ${first} "to" ${second}
        sbatch --array=$first-$second transm_arrays_5K.sbatch
        sleep 10;
done
