@echo off
rem LabLens Imaging Bridge: double-click to start. Edit the line below to change the settings.
rem   --aet       the name the machines send to
rem   --dicom-port the DICOM port on the machines' "destination" setting
rem   --data      where received studies are kept
rem   --lan --pin 123456   lets other computers open the app (choose your own PIN)
python lablens_bridge.py --aet LABLENS --dicom-port 11112 --http-port 8080 --data "%USERPROFILE%\lablens-data" --lan --pin 123456
pause
