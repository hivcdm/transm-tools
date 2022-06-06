import csv

import tensorflow as tf
import numpy as np
import pandas as pd
from tensorflow import keras
from tensorflow.keras import layers

import random
from math import *

# Taking the CSV file combined with inputs and outputs
csv_file = 'combined_a05_24_2022_ML.csv'
dataframe = pd.read_csv(csv_file)

# In the original dataset "FAIL" indicates the run was not failed
dataframe['target'] = np.where(dataframe['Status'] == 'FAIL', 0, 1)

# Drop un-used columns.
dataframe = dataframe.drop(columns=['ID', 'Status'])

val_dataframe = dataframe.sample(frac=0.2, random_state=1337)
train_dataframe = dataframe.drop(val_dataframe.index)

print(
    "Using %d samples for training and %d for validation"
    % (len(train_dataframe), len(val_dataframe))
)


def dataframe_to_dataset(dataframe):
    dataframe = dataframe.copy()
    labels = dataframe.pop("target")
    ds = tf.data.Dataset.from_tensor_slices((dict(dataframe), labels))
    ds = ds.shuffle(buffer_size=len(dataframe))
    return ds


train_ds = dataframe_to_dataset(train_dataframe)
val_ds = dataframe_to_dataset(val_dataframe)

for x, y in train_ds.take(1):
    print("Input:", x)
    print("Target:", y)

train_ds = train_ds.batch(32)
val_ds = val_ds.batch(32)

from tensorflow.keras.layers import IntegerLookup
from tensorflow.keras.layers import Normalization
from tensorflow.keras.layers import StringLookup


def encode_numerical_feature(feature, name, dataset):
    # Create a Normalization layer for our feature
    normalizer = Normalization()

    # Prepare a Dataset that only yields our feature
    feature_ds = dataset.map(lambda x, y: x[name])
    feature_ds = feature_ds.map(lambda x: tf.expand_dims(x, -1))

    # Learn the statistics of the data
    normalizer.adapt(feature_ds)

    # Normalize the input feature
    encoded_feature = normalizer(feature)
    return encoded_feature

chance_CSW_F = keras.Input(shape=(1,), name="chance_CSW_F")
prop_high_risk_M = keras.Input(shape=(1,), name="prop_high_risk_M")
prop_high_risk_F = keras.Input(shape=(1,), name="prop_high_risk_F")
num_acts_per_month_reg = keras.Input(shape=(1,), name="num_acts_per_month_reg")
high_risk_mult = keras.Input(shape=(1,), name="high_risk_mult")
high_risk_mult_CSW = keras.Input(shape=(1,), name="high_risk_mult_CSW")

part_acq_mult_steady = keras.Input(shape=(1,), name="part_acq_mult_steady")
steady_part_acq_rate_low = keras.Input(shape=(1,), name="steady_part_acq_rate_low")
reg_part_acq_rate_low = keras.Input(shape=(1,), name="reg_part_acq_rate_low")
casual_part_acq_rate_low = keras.Input(shape=(1,), name="casual_part_acq_rate_low")
csw_part_acq_rate_low = keras.Input(shape=(1,), name="csw_part_acq_rate_low")
steady_part_acq_rate_hi = keras.Input(shape=(1,), name="steady_part_acq_rate_hi")

reg_part_acq_rate_hi = keras.Input(shape=(1,), name="reg_part_acq_rate_hi")
casual_part_acq_rate_hi = keras.Input(shape=(1,), name="casual_part_acq_rate_hi")
csw_part_acq_rate_hi = keras.Input(shape=(1,), name="csw_part_acq_rate_hi")
risk_assortivity = keras.Input(shape=(1,), name="risk_assortivity")
param1 = keras.Input(shape=(1,), name="param1")

risk_assort_white = keras.Input(shape=(1,), name="risk_assort_white")
risk_assort_black = keras.Input(shape=(1,), name="risk_assort_black")
risk_assort_hispanic = keras.Input(shape=(1,), name="risk_assort_hispanic")
risk_assort_other = keras.Input(shape=(1,), name="risk_assort_other")

all_inputs = [
    chance_CSW_F,
    prop_high_risk_M,
    prop_high_risk_F,
    num_acts_per_month_reg,
    high_risk_mult,
    high_risk_mult_CSW,
    part_acq_mult_steady,
    steady_part_acq_rate_low,
    reg_part_acq_rate_low,
    casual_part_acq_rate_low,
    csw_part_acq_rate_low,
    steady_part_acq_rate_hi,
    reg_part_acq_rate_hi,
    casual_part_acq_rate_hi,
    csw_part_acq_rate_hi,
    risk_assortivity,
    param1,
    risk_assort_white,
    risk_assort_black,
    risk_assort_hispanic,
    risk_assort_other,
]

chance_CSW_F_encoded = encode_numerical_feature(chance_CSW_F, "chance_CSW_F", train_ds)
prop_high_risk_M_encoded = encode_numerical_feature(prop_high_risk_M, "prop_high_risk_M", train_ds)
prop_high_risk_F_encoded = encode_numerical_feature(prop_high_risk_F, "prop_high_risk_F", train_ds)
num_acts_per_month_reg_encoded = encode_numerical_feature(num_acts_per_month_reg, "num_acts_per_month_reg", train_ds)
high_risk_mult_encoded = encode_numerical_feature(high_risk_mult, "high_risk_mult", train_ds)
high_risk_mult_CSW_encoded = encode_numerical_feature(high_risk_mult_CSW, "high_risk_mult_CSW", train_ds)

part_acq_mult_steady_encoded = encode_numerical_feature(part_acq_mult_steady, "part_acq_mult_steady", train_ds)
steady_part_acq_rate_low_encoded = encode_numerical_feature(steady_part_acq_rate_low, "steady_part_acq_rate_low", train_ds)
reg_part_acq_rate_low_encoded = encode_numerical_feature(reg_part_acq_rate_low, "reg_part_acq_rate_low", train_ds)
casual_part_acq_rate_low_encoded = encode_numerical_feature(casual_part_acq_rate_low, "casual_part_acq_rate_low", train_ds)
csw_part_acq_rate_low_encoded = encode_numerical_feature(csw_part_acq_rate_low, "csw_part_acq_rate_low", train_ds)
steady_part_acq_rate_hi_encoded = encode_numerical_feature(steady_part_acq_rate_hi, "steady_part_acq_rate_hi", train_ds)

reg_part_acq_rate_hi_encoded = encode_numerical_feature(reg_part_acq_rate_hi, "reg_part_acq_rate_hi", train_ds)
casual_part_acq_rate_hi_encoded = encode_numerical_feature(casual_part_acq_rate_hi, "casual_part_acq_rate_hi", train_ds)
csw_part_acq_rate_hi_encoded = encode_numerical_feature(csw_part_acq_rate_hi, "csw_part_acq_rate_hi", train_ds)
risk_assortivity_encoded = encode_numerical_feature(risk_assortivity, "risk_assortivity", train_ds)
param1_encoded = encode_numerical_feature(param1, "param1", train_ds)
risk_assort_white_encoded = encode_numerical_feature(risk_assort_white, "risk_assort_white", train_ds)
risk_assort_black_encoded = encode_numerical_feature(risk_assort_black, "risk_assort_black", train_ds)
risk_assort_hispanic_encoded = encode_numerical_feature(risk_assort_hispanic, "risk_assort_hispanic", train_ds)
risk_assort_other_encoded = encode_numerical_feature(risk_assort_other, "risk_assort_other", train_ds)

all_features = layers.concatenate(
    [
        chance_CSW_F_encoded,
        prop_high_risk_M_encoded,
        prop_high_risk_F_encoded,
        num_acts_per_month_reg_encoded,
        high_risk_mult_encoded,
        high_risk_mult_CSW_encoded,
        part_acq_mult_steady_encoded,
        steady_part_acq_rate_low_encoded,
        reg_part_acq_rate_low_encoded,
        casual_part_acq_rate_low_encoded,
        csw_part_acq_rate_low_encoded,
        steady_part_acq_rate_hi_encoded,
        reg_part_acq_rate_hi_encoded,
        casual_part_acq_rate_hi_encoded,
        csw_part_acq_rate_hi_encoded,
        risk_assortivity_encoded,
        param1_encoded,
        risk_assort_white_encoded,
        risk_assort_black_encoded,
        risk_assort_hispanic_encoded,
        risk_assort_other_encoded,
    ]
)
fields = [
    "chance_CSW_F",
    "prop_high_risk_M",
    "prop_high_risk_F",
    "num_acts_per_month_reg",
    "high_risk_mult",
    "high_risk_mult_CSW",
    "part_acq_mult_steady",
    "steady_part_acq_rate_low",
    "reg_part_acq_rate_low",
    "casual_part_acq_rate_low",
    "csw_part_acq_rate_low",
    "steady_part_acq_rate_hi",
    "reg_part_acq_rate_hi",
    "casual_part_acq_rate_hi",
    "csw_part_acq_rate_hi",
    "risk_assortivity",
    "param1",
    "risk_assort_white",
    "risk_assort_black",
    "risk_assort_hispanic",
    "risk_assort_other",
]

x = layers.Dense(32, activation="relu")(all_features)
x = layers.Dropout(0.5)(x)
output = layers.Dense(1, activation="sigmoid")(x)
model = keras.Model(all_inputs, output)
model.compile("adam", "binary_crossentropy", metrics=["accuracy"])

# `rankdir='LR'` is to make the graph horizontal.
keras.utils.plot_model(model, show_shapes=True, rankdir="LR")

model.fit(train_ds, epochs=50, validation_data=val_ds)

sample1 = {
    "chance_CSW_F": 0.008284834064429,
    "prop_high_risk_M": 0.223923176722852,
    "prop_high_risk_F": 0.17273988019257,
    "num_acts_per_month_reg": 6.6116348138277,
    "high_risk_mult": 6.11986779305522,
    "high_risk_mult_CSW": 36.5413043648361,
    "part_acq_mult_steady": 0.152670256823028,
    "steady_part_acq_rate_low": 0.012824754903342,
    "reg_part_acq_rate_low": 0.002554187265602,
    "casual_part_acq_rate_low": 0.01236292900555,
    "csw_part_acq_rate_low": 0.000848544519025,
    "steady_part_acq_rate_hi":0.001957958624786,
    "reg_part_acq_rate_hi": 0.015631288384192,
    "casual_part_acq_rate_hi": 0.075659491048894,
    "csw_part_acq_rate_hi": 0.031006923536823,
    "risk_assortivity": 0.73910346753602,
    "param1": 0.540702690312932,
    "risk_assort_white": 0.854070269031293,
    "risk_assort_black": 0.761628107612517,
    "risk_assort_hispanic": 0.575698376643811,
    "risk_assort_other": 0.854070269031293,
}

sample2 = {
    "chance_CSW_F": 0.006079571351051,
    "prop_high_risk_M": 0.13140226988992,
    "prop_high_risk_F": 0.136284644580551,
    "num_acts_per_month_reg": 6.09016112344005,
    "high_risk_mult": 5.84051368588218,
    "high_risk_mult_CSW": 24.6199703716565,
    "part_acq_mult_steady": 0.091688862018602,
    "steady_part_acq_rate_low": 0.013601826225771,
    "reg_part_acq_rate_low": 0.008612653670933,
    "casual_part_acq_rate_low": 0.013520144136906,
    "csw_part_acq_rate_low": 0.000742204263422,
    "steady_part_acq_rate_hi":0.001247135968016,
    "reg_part_acq_rate_hi": 0.050302321636847,
    "casual_part_acq_rate_hi": 0.078964586866697,
    "csw_part_acq_rate_hi": 0.018273046975161,
    "risk_assortivity": 0.692632278561035,
    "param1": 0.067908022755324,
    "risk_assort_white": 0.806790802275532,
    "risk_assort_black": 0.742716320910213,
    "risk_assort_hispanic": 0.509507123185745,
    "risk_assort_other": 0.806790802275532,
}
input_dict = {name: tf.convert_to_tensor([value]) for name, value in sample1.items()}
predictions = model.predict(input_dict)
print(predictions[0][0])

input_dict = {name: tf.convert_to_tensor([value]) for name, value in sample2.items()}
predictions = model.predict(input_dict)
print(predictions[0][0])

ID = 0
row_drawn_samples = []
for i in range(0,10000):
    R1 = random.uniform(0.0047, 0.011)
    R2 = random.uniform(0.138, 0.36)
    R3 = random.uniform(0.024, 0.27)
    R4 = random.uniform(6, 8)
    R5 = random.uniform(1, 10)
    R6 = random.uniform(30, 50)
    R7 = random.uniform(0, 1)
    R8 = random.uniform(0.008, 0.01438)
    R9 = random.uniform(0.0008,	0.01735)
    R10 = random.uniform(0.01056, 0.03384)
    R11 = random.uniform(0.00044, 0.001)
    R12 = random.uniform(0.56, 0.82)
    R13 = random.uniform(0.015, 0.85)
    draw_sample = {
        "chance_CSW_F": R1,
        "prop_high_risk_M": R2,
        "prop_high_risk_F": R3,
        "num_acts_per_month_reg": R4,
        "high_risk_mult": R5,
        "high_risk_mult_CSW": R6,
        "part_acq_mult_steady": R7,
        "steady_part_acq_rate_low": R8,
        "reg_part_acq_rate_low": R9,
        "casual_part_acq_rate_low": R10,
        "csw_part_acq_rate_low": R11,
        "steady_part_acq_rate_hi": R8*R7,
        "reg_part_acq_rate_hi": R9*R5,
        "casual_part_acq_rate_hi": R10*R5,
        "csw_part_acq_rate_hi": R11*R6,
        "risk_assortivity": R12,
        "param1": R13,
        "risk_assort_white": 0.8 + R13*0.1,
        "risk_assort_black": 0.74 + R13*0.04,
        "risk_assort_hispanic": 0.5 + R13*0.14,
        "risk_assort_other": 0.8 + R13*0.1,
    }
    input_dict = {name: tf.convert_to_tensor([value]) for name, value in draw_sample.items()}
    predictions = model.predict(input_dict)
    if predictions[0][0] > 0.70:
        print('*')
        ID = ID + 1
        row_drawn_samples.append([ID, R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R8*R7, R9*R5, R10*R5, R11*R6, R12, R13,
                            0.8 + R13*0.1, 0.74 + R13*0.04, 0.5 + R13*0.14, 0.8 + R13*0.1, predictions[0][0]])

header = ['ID'] + fields + ['prediction']
with open('predicted_pass_params.csv', 'w') as csvfile:
    writer_predicted = csv.writer(csvfile)
    writer_predicted.writerow(header)
    writer_predicted.writerows(row_drawn_samples)
