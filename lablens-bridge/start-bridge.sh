#!/bin/sh
python3 lablens_bridge.py --aet LABLENS --dicom-port 11112 --http-port 8080 --data "$HOME/lablens-data" --lan --pin 123456
