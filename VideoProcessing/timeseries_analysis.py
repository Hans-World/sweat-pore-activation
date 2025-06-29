import marimo

__generated_with = "0.13.15"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import marimo as mo
    import pandas as pd
    import numpy as np
    import re, os
    import matplotlib.pyplot as plt
    return mo, pd, plt, re


@app.cell(hide_code=True)
def _(pd, re):
    # Data Loading Functions
    def get_EDA_data(file):
        df = pd.read_excel(f'EDA_data/{file}')
        time_points = df['Column1'].values
        eda_values = df['Column2'].values

         # Convert time from minutes to seconds
        time_points_seconds = time_points * 60

        return time_points_seconds, eda_values

    def get_prediction_data(participant):
        # text = "frame0171 have Pores [label1]: 175"
        data = [] # Initialization

        with open(f'Prediction_data/prediction_{participant}.txt', 'r') as file:
            content = file.read()

        # Pattern to match: "frame0171 have Pores [label1]: 175"
        pattern = r"frame(\d+) have Pores \[label1\]: (\d+)"
        matches = re.findall(pattern, content) # Find the pattern in the content 

        for match in matches:
            frame_number = int(match[0])
            pore_count = int(match[1])
            data.append((frame_number, pore_count))

        return data

    def process_data(participant):
        # Load my data
        eda_file = f'EDA_{participant}.xlsx'
        prediction_data = get_prediction_data(participant)
        pore_frames, pore_counts = zip(*prediction_data)
        eda_time, eda_values = get_EDA_data(eda_file)

        # Create DataFrames
        spa_df = pd.DataFrame({
            'frame': pore_frames,
            'pore_count': pore_counts
        })

        eda_df = pd.DataFrame({
            'time': eda_time,
            'eda_value': eda_values
        })

        return spa_df, eda_df

    # Call the function
    participant = 'R'
    spa_df, eda_df = process_data(participant)
    return eda_df, spa_df


@app.cell
def _(eda_df, spa_df):
    # Verify the conversion
    print("Data loaded successfully!")
    print("-------------------------")
    print(f"SPA data: {len(spa_df)} frames")
    print(f"SPA frame range: {spa_df['frame'].min()} to {spa_df['frame'].max()} seconds")
    spa_sampling_rate = round(len(spa_df)/spa_df['frame'].max())
    print(f"SPA sampling rate: {spa_sampling_rate} fps")

    print(f"EDA data: {len(eda_df)} time points")
    print(f"EDA time range: {eda_df['time'].min():.2f} to {eda_df['time'].max():.2f} seconds")
    eda_sampling_rate = round(len(eda_df)/eda_df['time'].max())
    print(f"EDA sampling rate: {eda_sampling_rate} dps")
    return eda_sampling_rate, spa_sampling_rate


@app.cell
def _(eda_sampling_rate, spa_sampling_rate):
    # Calculate the scaling factor
    scaling_factor = eda_sampling_rate / spa_sampling_rate
    print(f"SPA sampling rate: {spa_sampling_rate} samples/second")
    print(f"EDA sampling rate: {eda_sampling_rate:.0f} samples/second") 
    print(f"Scaling factor: {scaling_factor:.0f}x")
    return (scaling_factor,)


@app.cell(hide_code=True)
def _(mo):
    window_slider = mo.ui.slider(
        start=1,  # Now can use decimals!
        stop=175,
        step=1,
        value=5,
        label="Window Size (Smoothness Level)"
    )

    window_slider
    return (window_slider,)


@app.cell(hide_code=True)
def _(eda_df, scaling_factor, spa_df, window_slider):
    # Create Smoothed Data
    spa_window = window_slider.value
    eda_window = int(window_slider.value * scaling_factor)  # scaling_factor = 2000

    smoothed_spa_df = spa_df.rolling(spa_window).mean()
    smoothed_eda_df = eda_df.rolling(eda_window).mean()

    # Create subplots side by side
    # fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    # # SPA plot (left)
    # ax1.plot(spa_df['frame'], spa_df['pore_count'], label="Original")
    # ax1.plot(smoothed_spa_df['frame'], smoothed_spa_df['pore_count'], label="Smoothed")
    # ax1.legend()
    # ax1.set_title("SPA")
    # ax1.set_xlabel("fps")
    # ax1.set_ylabel("Pore Counts")

    # # EDA plot (right)
    # ax2.plot(eda_df['time'], eda_df['eda_value'], label="Original")
    # ax2.plot(smoothed_eda_df['time'], smoothed_eda_df['eda_value'], label="Smoothed")
    # ax2.legend()
    # ax2.set_title("EDA")
    # ax2.set_xlabel("Time")
    # ax2.set_ylabel("EDA Value")

    # plt.tight_layout()
    # plt.show()
    return eda_window, spa_window


@app.cell
def _(eda_df, spa_df):
    # Normalize y-axis for both EDA and SPA graphs 
    eda_df['z-score_eda_value'] = (eda_df['eda_value'] - eda_df['eda_value'].mean())/eda_df['eda_value'].std()
    eda_df['z-score normalization'] = (eda_df['z-score_eda_value'] - eda_df['z-score_eda_value'].min())/(eda_df['z-score_eda_value'].max() - eda_df['z-score_eda_value'].min())

    spa_df['z-score_pore_count'] = (spa_df['pore_count'] - spa_df['pore_count'].mean())/spa_df['pore_count'].std()
    spa_df['z-score normalization'] = (spa_df['z-score_pore_count'] - spa_df['z-score_pore_count'].min())/(spa_df['z-score_pore_count'].max() - spa_df['z-score_pore_count'].min())

    # Scale spa_df frames to match eda_df time range
    spa_time_max = spa_df['frame'].max()
    eda_time_max = eda_df['time'].max()

    time_scaling_factor = eda_time_max / spa_time_max
    spa_df['frame_scaled'] = spa_df['frame'] * time_scaling_factor
    # print(spa_df)

    # Plot the Graphs 
    # plt.plot(spa_df['frame_scaled'], spa_df['z-score normalization'], label="SPA")
    # plt.plot(eda_df['time'], eda_df['z-score normalization'], label="EDA")
    # plt.legend()
    # plt.xlabel('Senconds')
    # plt.ylabel('Z-score normalization')
    # plt.show()
    return


@app.cell
def _(eda_df, eda_window, plt, spa_df, spa_window):
    # print("-- Data Exploratory --")
    # print(spa_df.head())
    # Shift the time for the EDA data 
    eda_df['shifted_time'] = eda_df['time'] + 3.5 # manually shifted
    # print(eda_df.head())

    # smoothing
    # print("-- Smoothing --")
    # 1. Calculate the sample rate 
    # print(f"SPA data: {len(spa_df)} frames")
    spa_data_rate = round(len(spa_df)/spa_df['frame_scaled'].max())
    # print(f"EDA data: {len(eda_df)} seconds")
    eda_data_rate = round(len(eda_df)/eda_df['time'].max())
    # 2. Calculate the scaling ratio 
    scaling_ratio = eda_data_rate / spa_data_rate
    # print(f"SPA Data rate: {spa_data_rate} Data/second")
    # print(f"EDA Data rate: {eda_data_rate:.0f} Data/second") 
    # print(f"Scaling factor: {scaling_ratio:.0f}x")

    # Create Smoothed Data

    spa_smoothed_df = spa_df.rolling(spa_window).mean()
    eda_smoothed_df = eda_df.rolling(eda_window).mean()

    # Save the data as CSV

    # Plot the Graphs 
    # print("-- Data Vis --")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    ax1.plot(spa_df['frame_scaled'], spa_df['z-score normalization'], label="SPA")
    ax1.plot(eda_df['shifted_time'], eda_df['z-score normalization'], label="EDA")
    ax1.legend()
    ax1.set_xlabel('Senconds')
    ax1.set_ylabel('Z-score normalization')
    ax1.set_title("Original Graph")

    ax2.plot(spa_smoothed_df['frame_scaled'], spa_smoothed_df['z-score normalization'], label="Smoothed SPA")
    ax2.plot(eda_smoothed_df['shifted_time'], eda_smoothed_df['z-score normalization'], label="Smoothed_EDA")
    ax2.legend()
    ax2.set_xlabel('Senconds')
    ax2.set_ylabel('Z-score normalization')
    ax2.set_title("Smoothed Graph")


    plt.show()
    return


@app.cell
def _(eda_df, spa_df):
    eda_df.to_csv('eda_data.csv', index=False)
    spa_df.to_csv('spa_data.csv', index=False)
    return


if __name__ == "__main__":
    app.run()
