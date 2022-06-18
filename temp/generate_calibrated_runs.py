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
        layers.Dense(64, activation='relu'),
        layers.Dense(64, activation='relu'),

        layers.Dense(2)
    ])

    model.compile(loss='mean_absolute_error', 
    optimizer=tf.keras.optimizers.Adam(0.001))
    
    return model

# Plotting functionality
def plot_loss(history):
    plt.plot(history.history['loss'], label='Training Loss', color="blue")
    plt.plot(history.history['val_loss'], label='Validation Loss', color="red")
    plt.ylim([0, 10])
    plt.xlabel('Epoch')
    plt.ylabel('Error [Extrusion Force (N)]')
    plt.legend()
    plt.grid(True)
    
    plt.savefig("plot_loss.png")

# Plotting simulated and surrogate predictions 
def plot_goodness_fit(labels_array, predictions_array, title):
    plt.close()
    plt.axes(aspect='equal')
    plt.scatter(labels_array, predictions_array, color="blue", edgecolors="none", alpha=0.1)
    plt.xlabel('Simulated')
    plt.ylabel('Surrogate')
    plt.title(title)
    lims = [min(labels_array), max(labels_array)]
    plt.plot(np.linspace(0,max(labels_array)), np.linspace(0,max(labels_array)), '--',linewidth=0.5, color='black')
    plt.xlim(lims)
    plt.ylim(lims)

    plt.savefig("fit_"+title.replace(" ", "_")+".png")


if __name__ == '__main__':

    # Defininf the column headers
    column_names = ['density (kg/m^3)', 'Dneedle (mm)',	'film_thickness0 (nm)', 'Lneedle0 (mm)', 'VelocityDirect (mm/s)', 'viscosity (cP)', 
    'DragForceConstantH_DYNA (N)', 'PressureForce (N)']

    # The dataset should not have any headers
    raw_dataset = pd.read_csv('5000_runs_results_ALLForce.csv', names=column_names, na_values='?', comment='\t', sep=',', skipinitialspace=True)

    # Defining tarining, testing and validation sets
    dataset = raw_dataset.copy()

    train_dataset = dataset.sample(frac=0.8, random_state=1130)
    test_dataset = dataset.drop(train_dataset.index)


    train_features = train_dataset.copy()
    test_features = test_dataset.copy()

    train_labels = train_features[[ 'DragForceConstantH_DYNA (N)', 'PressureForce (N)']].copy()
    test_labels = test_features[[ 'DragForceConstantH_DYNA (N)', 'PressureForce (N)']].copy()

    train_features = train_features.drop([ 'DragForceConstantH_DYNA (N)', 'PressureForce (N)'], axis=1)
    test_features = test_features.drop([ 'DragForceConstantH_DYNA (N)', 'PressureForce (N)'], axis=1)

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
        batch_size=64,
        verbose=1, epochs=500) 


    plot_loss(history)

    test_results['dnn_model'] = dnn_model.evaluate(test_features, test_labels, verbose=1)

    pd.DataFrame(test_results, index=['Mean absolute error [Extrusion Force (N)]']).T

    test_predictions = dnn_model.predict(test_features)

    err = (test_labels['DragForceConstantH_DYNA (N)']**2 - test_predictions[:,0]**2)

    plot_goodness_fit(test_labels['DragForceConstantH_DYNA (N)'], test_predictions[:,0], "Friction Force")

    plot_goodness_fit(test_labels['PressureForce (N)'], test_predictions[:,1],"Pressure Force")


    sample1 = {
        "density (kg/m^3)": [990.94],
        "Dneedle (mm)": [0.34150],
        "film_thickness0 (nm)": [94.862], 
        "Lneedle0 (mm)": [17.627], 
        "VelocityDirect (mm/s)": [14.248], 
        "viscosity (cP)": [11.889], 
        }


    print(pd.DataFrame.from_dict(sample1))
    predictions = dnn_model.predict(pd.DataFrame.from_dict(sample1))
    print(predictions)

    dnn_model.save('dnn_model')
