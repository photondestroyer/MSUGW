# Need to activate the hyriver environment for this
import pandas as pd
import py3dep  # Library for elevation data based on coordinates
import numpy as np

#%% Load nearest stream attributes data
df = pd.read_csv('NearestStreamAttributes_Merged.csv')

#%% Initialize lists to store well and stream elevations
well_elevations = []
stream_elevations = []

# Loop through each row in the DataFrame
for i in range(len(df)):
    print(i)  # Print the index for progress tracking
    # Get elevation for well coordinates
    well_elevations.append(py3dep.elevation_bycoords([df['lon'].iloc[i], df['lat'].iloc[i]]))
    # Get elevation for nearest stream coordinates
    stream_elevations.append(py3dep.elevation_bycoords([df['NEAR_lon'].iloc[i], df['NEAR_lat'].iloc[i]]))

# Add well and stream elevations to the DataFrame
df['Well Elev'] = well_elevations
df['Stream Elev'] = stream_elevations

#%% Load bankfull width and depth data
bankfull = pd.read_csv('BANKFULL_CONUS.txt')  #This file can be downloaded from https://www.sciencebase.gov/catalog/item/5cf02bdae4b0b51330e22b85

# Initialize lists for bankfull width and height
bfw = []
bfh = []

# Loop through each row in the DataFrame
for i in range(len(df)):
    try:
        # Get bankfull width and depth for the given COMID
        bfw.append(bankfull[bankfull['COMID'] == df['COMID'].iloc[i]]['BANKFULL_WIDTH'].iloc[0])
        bfh.append(bankfull[bankfull['COMID'] == df['COMID'].iloc[i]]['BANKFULL_DEPTH'].iloc[0])
    except:
        # If COMID not found, append zeros
        bfw.append(0)
        bfh.append(0)

# Add bankfull width and depth to the DataFrame
df['Bankfull Width'] = bfw
df['Bankfull Depth'] = bfh

#%% Load site information data
stns = pd.read_csv('SiteInfo.csv')
ids = []

# Loop through each row in the DataFrame
for i in range(len(df)):
    # Calculate distances to all site coordinates
    distances = np.sqrt((np.array(stns['lat']) - df['lat'].iloc[i])**2 + (np.array(stns['lon']) - df['lon'].iloc[i])**2)

    # Find index of the nearest site
    nearest_index = np.argmin(distances)
    
    print(nearest_index, stns['ID'].iloc[nearest_index])  # Print nearest site ID for tracking
    
    # Append the nearest site's ID
    ids.append(stns['ID'].iloc[nearest_index])
    
# Add nearest site IDs to the DataFrame
df['ID'] = ids

#%% Load groundwater level (GWL) data
path = 'GWL/'
gwl = []

# Loop through each row in the DataFrame
for i in range(len(df)):
    # Load GWL data for the given site ID
    ts = pd.read_csv(path + str(df['ID'].iloc[i]) + '-GWL-FINAL.csv.csv')
    # Calculate the median GWL value, ignoring NaNs
    gwl.append((ts['GWL'][~ts['GWL'].isna()]).median())
    
# Add median GWL depth to the DataFrame
df['GWL_depth'] = gwl

#%% Calculate height above stream based on elevation data
df['Height above stream'] = df['Well Elev'] - df['GWL_depth'] - df['Stream Elev'] + df['Bankfull Depth']

# Uncomment the following lines for filtering the DataFrame based on conditions
# df[(df['Height above stream'] > 0) | (df['NEAR_DIST'] > 1000)]
# df[(df['Height above stream'] > 0) | (df['NEAR_DIST'] > 250) | (df['Bankfull Width'] < 5)]

# Save the final DataFrame to a CSV file
df.to_csv('NearestStreamInfo.csv')
