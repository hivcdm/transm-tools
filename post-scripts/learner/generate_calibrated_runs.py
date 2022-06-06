import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Make NumPy printouts easier to read.
np.set_printoptions(precision=3, suppress=True)

import tensorflow as tf

from tensorflow import keras
from tensorflow.keras import layers

print(tf.__version__)

# To get rid of a annoying warning!
import os
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE"

# Function to build the model
def build_and_compile_model(norm):
    model = keras.Sequential([
        norm,
        layers.Dense(16, activation='relu'),
        layers.Dense(16, activation='relu'),

        layers.Dense(16, activation='relu'),

        layers.Dense(1)
    ])

    model.compile(loss='mean_absolute_error', 
    optimizer=tf.keras.optimizers.Adam(0.001))
    
    return model

# Plotting functionality
def plot_loss(history):
    plt.plot(history.history['loss'], label='loss')
    plt.plot(history.history['val_loss'], label='val_loss')
    plt.ylim([0, 10])
    plt.xlabel('Epoch')
    plt.ylabel('Error [Extrusion Force]')
    plt.legend()
    plt.grid(True)
    plt.savefig("plot_loss.png")

# Defininf the column headers
column_names = ['Dneedle (mm)',	'film_thickness0 (nm)', 'Lneedle0 (mm)', 'VelocityDirect (mm/s)', 'viscosity (cP)', 'Extrusion Force (N)']

# The dataset should not have any headers
raw_dataset = pd.read_csv('1000_runs_results_cleaned.csv', names=column_names, na_values='?', comment='\t', sep=',', skipinitialspace=True)

# Defining tarining, testing and validation sets
dataset = raw_dataset.copy()

train_dataset = dataset.sample(frac=0.8, random_state=0)
test_dataset = dataset.drop(train_dataset.index)

train_features = train_dataset.copy()
test_features = test_dataset.copy()

train_labels = train_features.pop('Extrusion Force (N)')
test_labels = test_features.pop('Extrusion Force (N)')

# Normalization
normalizer = keras.layers.Normalization(axis=-1)
normalizer.adapt(np.array(train_features))

test_results = {}

dnn_model = build_and_compile_model(normalizer)
dnn_model.summary()
history = dnn_model.fit(
    train_features,
    train_labels,
    validation_split=0.2,
    verbose=1, epochs=500) 


plot_loss(history)

test_results['dnn_model'] = dnn_model.evaluate(test_features, test_labels, verbose=1)

pd.DataFrame(test_results, index=['Mean absolute error [Extrusion Force]']).T

test_predictions = dnn_model.predict(test_features).flatten()


plt.close()
a = plt.axes(aspect='equal')
plt.scatter(test_labels, test_predictions)
plt.xlabel('Simulated [Extrusion Forces]')
plt.ylabel('Surrogate [Extrusion Forces]')
lims = [min(test_labels), max(test_labels)]
plt.plot(np.linspace(0,400), np.linspace(0,400), '--', 'k')
plt.xlim(lims)
plt.ylim(lims)

plt.savefig("fit.png")

corr_matrix = np.corrcoef(test_labels, test_predictions)
corr = corr_matrix[0,1]
R_sq = corr**2

print(R_sq)


sample1 = {
    "Dneedle (mm)": [0.21402],
    "film_thickness0 (nm)": [109.9], 
    "Lneedle0 (mm)": [16.848], 
    "VelocityDirect (mm/s)": [10.760], 
    "viscosity (cP)": [2.901], 
    }


print(pd.DataFrame.from_dict(sample1))
# input_dict = {name: tf.convert_to_tensor([value]) for name, value in sample1.items()}
predictions = dnn_model.predict(pd.DataFrame.from_dict(sample1))
print(predictions)

dnn_model.save('dnn_model')

reloaded = tf.keras.models.load_model('dnn_model')

test_results['reloaded'] = reloaded.evaluate(
    test_features, test_labels, verbose=0)
