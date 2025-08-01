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
    return mo, np, pd, plt, re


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
    participant = 'D'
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


    global_min = min(spa_df['z-score_pore_count'].min(), eda_df['z-score_eda_value'].min())
    global_max = max(spa_df['z-score_pore_count'].max(),eda_df['z-score_eda_value'].max())
    global_diff = global_max - global_min

    eda_df['normalization'] = (eda_df['z-score_eda_value'] - global_min)/global_diff
    spa_df['normalization'] = (spa_df['z-score_pore_count'] - global_min)/global_diff
    eda_df['normalization'] = eda_df['normalization'] - eda_df['normalization'].mean()
    spa_df['normalization'] = spa_df['normalization'] - spa_df['normalization'].mean()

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
    return eda_smoothed_df, spa_smoothed_df


@app.cell
def _(eda_df, spa_df):
    eda_df.to_csv('eda_data.csv', index=False)
    spa_df.to_csv('spa_data.csv', index=False)
    return


@app.cell
def _(eda_smoothed_df, plt, spa_smoothed_df):
    from scipy.signal import find_peaks

    # Create subplots side by side 
    fig_peaks, (ax1_peaks, ax2_peaks) = plt.subplots(1, 2, figsize=(15, 6))

    # SPA analysis 
    spa_x = spa_smoothed_df['z-score normalization']
    spa_peaks, _ = find_peaks(spa_x, prominence=0.18)

    # Find valleys (peaks of inverted signal)
    spa_valleys, _ = find_peaks(-spa_x, prominence=0.18)

    # Plot SPA data 
    ax1_peaks.plot(spa_x, label='SPA Signal', color='blue')
    ax1_peaks.plot(spa_peaks, spa_x[spa_peaks], "x", color='red', markersize=8, label=f'Peaks ({len(spa_peaks)})')
    ax1_peaks.plot(spa_valleys, spa_x[spa_valleys], "v", color='green', markersize=8, label=f'Valleys ({len(spa_valleys)})')
    ax1_peaks.set_title('SPA Analysis')
    ax1_peaks.set_xlabel('Index')
    ax1_peaks.set_ylabel('Z-score Normalization')
    ax1_peaks.legend()
    ax1_peaks.grid(True, alpha=0.3)

    # ----------------------------------------------------- #

    # EDA analysis
    eda_x = eda_smoothed_df['z-score normalization']

    # Find peaks
    eda_peaks, _ = find_peaks(eda_x, prominence=0.18)

    # Find valleys (peaks of inverted signal)
    eda_valleys, _ = find_peaks(-eda_x, prominence=0.18)

    # Plot EDA data
    ax2_peaks.plot(eda_x, label='EDA Signal', color='blue')
    ax2_peaks.plot(eda_peaks, eda_x[eda_peaks], "x", color='red', markersize=8, label=f'Peaks ({len(eda_peaks)})')
    ax2_peaks.plot(eda_valleys, eda_x[eda_valleys], "v", color='green', markersize=8, label=f'Valleys ({len(eda_valleys)})')
    ax2_peaks.set_title('EDA Analysis')
    ax2_peaks.set_xlabel('Index')
    ax2_peaks.set_ylabel('Z-score Normalization')
    ax2_peaks.legend()
    ax2_peaks.grid(True, alpha=0.3)


    plt.tight_layout()
    plt.show()
    return


@app.cell
def _(pd):
    # Data Comparison
    data = {
        'participant': ['R', 'R2', 'D', 'D2', 'D3', 'D4'],
        'spa_peaks': [7, 7, 7, 7, 11, 5],
        'spa_valleys': [7, 7, 7, 7, 11, 4],
        'eda_peaks': [7, 7, 11, 7, 10, 5],
        'eda_valleys': [9, 7, 12, 9, 12, 6]
    }
    df = pd.DataFrame(data)
    print(df)
    return (df,)


@app.cell
def _(df, np, plt):
    # create two plots 
    fig_comparison, (ax1_comparison, ax2_comparison) = plt.subplots(1, 2, figsize=(15, 6))


    # Get the peaks correlation
    peaks_corr = df['spa_peaks'].corr(df['eda_peaks'])

    # Graph 1: SPA Peaks vs EDA Peaks
    ax1_comparison.scatter(df['spa_peaks'], df['eda_peaks'], s=100, alpha=0.7, color='red')

    # Add correlation line for peaks
    z1 = np.polyfit(df['spa_peaks'], df['eda_peaks'], 1)
    p1 = np.poly1d(z1)
    ax1_comparison.plot(df['spa_peaks'], p1(df['spa_peaks']), "b--", alpha=0.8, linewidth=2, label=f'Correlation line')

    ax1_comparison.set_xlabel('SPA Peaks')
    ax1_comparison.set_ylabel('EDA Peaks')
    ax1_comparison.set_title(f'SPA Peaks vs EDA Peaks (r = {peaks_corr:.3f})')
    ax1_comparison.grid(True, alpha=0.3)


    # Get the valleys correlation
    valleys_corr = df['spa_valleys'].corr(df['eda_valleys'])

    # Graph 2: SPA Valleys vs EDA Valleys
    ax2_comparison.scatter(df['spa_valleys'], df['eda_valleys'], s=100, alpha=0.7, color='green')

    # Add correlation line for valleys
    z2 = np.polyfit(df['spa_valleys'], df['eda_valleys'], 1)
    p2 = np.poly1d(z2)
    ax2_comparison.plot(df['spa_valleys'], p2(df['spa_valleys']), "b--", alpha=0.8, linewidth=2, label=f'Correlation line')

    ax2_comparison.set_xlabel('SPA Valleys')
    ax2_comparison.set_ylabel('EDA Valleys')
    ax2_comparison.set_title(f'SPA Valleys vs EDA Valleys (r = {valleys_corr:.3f})')
    ax2_comparison.grid(True, alpha=0.3)

    # Present graph
    plt.tight_layout()
    plt.show()
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
