The tasks corresponding to each TTL window correspond to the CyberGlove filenames with task name and timestamp. 

Example: Fourth TTL window corresponds to the task nHOC2 (no stim Hand Open Close Task). 
First TTL window starts on the sample in the ECoG mat file.

ECoG_TTL.mat vars
- TTL contains TTL voltages extracted from Nihon Kohden File (samples are parallel to ECoG)
- chEEG contains the ECoG from the electrode that recorded stimulation artifacts (samples parallel to TTL)
- TTLwindow contains the sample index for each task's start and stop samples corresponding to a TTL task window.

CyberGlove Files
- See CyberGlove sensor mapping pdf for index corresponding to each joint. 
Note: PDF indicies starts at 0 and MATLAB starts at 1 so shift PDF up one. Index MCP is 5 in MATLAB not 4.
- f = filtered
- deg = degrees
- no deg = radians
- rawData = uncalibrated

TekScan Mat Files
- data_f = filtered pressure/force at each sensor across task time
- sumF = force summed across mat across task time