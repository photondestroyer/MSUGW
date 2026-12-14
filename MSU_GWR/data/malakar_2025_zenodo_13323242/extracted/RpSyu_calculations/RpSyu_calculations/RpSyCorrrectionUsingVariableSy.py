
  

import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

# List all files in the specified directories
gwlfiles = os.listdir('GWL/')
rcgfiles = os.listdir('RpSy/')

# Initialize a list to check if filenames match
chk = []
for i in range(len(gwlfiles)):
    # Check if the relevant parts of the filenames are equal (excluding extensions)
    chk.append(gwlfiles[i][0:-18] == rcgfiles[i][0:-13])

# Verify if all filenames match
if np.all(chk):
    print("All files names are properly imported")

# Read Van Genuchten parameters from an Excel file
vg_params = pd.read_excel('Van Genutchen Params.xlsx')

# Process each groundwater level file and corresponding recharge file
for i in range(len(gwlfiles)):
    # Load groundwater level data and recharge data
    gwl = pd.read_csv('GWL/' + gwlfiles[i])
    rcg = pd.read_csv('RpSy/' + rcgfiles[i])
    
    # Extract depth and recharge data
    depth = gwl['GWL']
    rcg = rcg['RpSy']
    
    # Extract station identifier from filename
    stn = gwlfiles[i][0:-18]
    
    # Retrieve parameters (alpha and n) for the current station from the dataframe
    alpha = 10**vg_params[vg_params['ID'] == int(stn)]['alpha'].iloc[0]  # Convert alpha from log scale
    n = vg_params[vg_params['ID'] == int(stn)]['n'].iloc[0]
    
    # Calculate the correction factor using the Van Genuchten equation
    factor = 1 - 1 / ((1 + (alpha * depth)**n)**(1 - 1/n))
    
    # Correct the recharge data based on the calculated factor
    rcg_corr = np.array(rcg) * np.array(factor.iloc[1:])

    # Save the corrected recharge data to a CSV file
    pd.DataFrame(rcg_corr, index=gwl['Date'].iloc[1:]).to_csv('CorrectedRpSy/' + rcgfiles[i])

    # Save the combined recharge time series (original, corrected, and factors) to a CSV file
    pd.DataFrame(np.array([rcg, rcg_corr, factor.iloc[1:]]).T, columns=['RpSy', 'RpSyu', 'Sy / Syu'], index=gwl['Date'].iloc[1:]).to_csv('CombinedRechargeTimeseries/' + rcgfiles[i])
