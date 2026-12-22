#!/usr/bin/python3
import csv
import os
import subprocess
import random
import re
import requests
import time
import sys
import fcntl

from selenium import webdriver
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.action_chains import ActionChains

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# Prevent overlapping runs of the script with a lock file.
LOCKFILE = "/tmp/snap.py.lock"
lock_fp = open(LOCKFILE, "w")
try:
    fcntl.flock(lock_fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError:
    sys.exit(0)  # another instance running — exit quietly

xymon = os.getenv("XYMON")
xymsrv = os.getenv("XYMSRV")

DEFAULT_REQUEST_TIMEOUT = 600  # 10 minutes max per HTTP request

session = requests.Session()
adapter = HTTPAdapter(
    max_retries=Retry(total=0, connect=0, read=0, redirect=0, status=0)
)
session.mount("http://", adapter)
session.mount("https://", adapter)

options = Options()
options.headless = True

caps = DesiredCapabilities().FIREFOX
caps["pageLoadStrategy"] = "eager"

driver = webdriver.Firefox(
    desired_capabilities=caps,
    options=options,
    executable_path="/usr/bin/geckodriver",
    service_log_path="/tmp/geckodriver.log",
)

driver.set_page_load_timeout(900)
actions = ActionChains(driver)

tests = {
    "northernclimatereports.org": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#temperature tbody td span').length > 200",
            "text": "Temperature table is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#temp-chart .legend .traces').length > 5",
            "text": "Temperature chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('.report--temperature-indicators tbody td span').length > 80",
            "text": "Temperature indicators chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#precipitation tbody td span').length > 200",
            "text": "Precipitation table is populated",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#precip-chart .legend .traces').length > 5",
            "text": "Precipitation chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('.report--precipitation-indicators tbody td span').length > 80",
            "text": "Precipitation indicators chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#hydrology tbody td span').length > 200",
            "text": "Hydrology tables are populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#hydrology .leaflet-tile-loaded').length > 200",
            "text": "Hydrology mini-maps loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#permafrost .leaflet-tile-loaded').length > 40",
            "text": "Permafrost mini-maps loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#permafrost-top-chart .legend .traces').length > 3",
            "text": "Permafrost depth to top of permafrost chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": """
                return _.filter(document.querySelectorAll('#wildfire .leaflet-tile-loaded'), (tile) => {
                    return tile.src.indexOf('flammability') != -1
                }).length > 20
            """,
            "text": "Flammability mini-maps loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#wildfire-flammability-chart .legend .traces').length > 5",
            "text": "Flammability chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": """
                return _.filter(document.querySelectorAll('#wildfire .leaflet-tile-loaded'), (tile) => {
                    return tile.src.indexOf('vegetation') != -1
                }).length > 20
            """,
            "text": "Vegetation type mini-maps loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#wildfire-veg-change-chart .legend .traces').length > 5",
            "text": "Vegetation type chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#climate-protection-beetles tbody td').length > 40",
            "text": "Climate protection from beetles tables are populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://northernclimatereports.org/report/community/AK124#results",
            "javascript": "return document.querySelectorAll('#climate-protection-beetles .leaflet-tile-loaded').length > 40",
            "text": "Climate protection from beetles mini-maps loaded.",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/temperature/point/{lat}/{lon}?format=csv",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Temperature API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/precipitation/point/{lat}/{lon}?format=csv",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Precipitation API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/indicators/base/point/{lat}/{lon}?format=csv",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Indicators API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/eds/hydrology/point/{lat}/{lon}?format=csv",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Hydrology API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/permafrost/point/{lat}/{lon}?format=csv",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Permafrost API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/alfresco/flammability/local/{lat}/{lon}?format=csv",
            "lat_range": [63.72, 64.40],
            "lon_range": [-157.15, -154.20],
            "text": "Flammability API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/alfresco/veg_type/local/{lat}/{lon}?format=csv",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Vegetation type API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/beetles/point/{lat}/{lon}?format=csv",
            "lat_range": [64.55, 65.80],
            "lon_range": [-158, -156],
            "text": "Climate protection from beetles API endpoint CSV is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/taspr/point/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Temperature and precipitation API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/indicators/base/point/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Indicators API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/eds/hydrology/point/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Hydrology API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/permafrost/point/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Permafrost API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/alfresco/flammability/local/{lat}/{lon}",
            "lat_range": [63.72, 64.40],
            "lon_range": [-157.15, -154.20],
            "text": "Flammability API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/alfresco/veg_type/local/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Vegetation type API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/beetles/point/{lat}/{lon}",
            "lat_range": [64.55, 65.80],
            "lon_range": [-158, -156],
            "text": "Climate protection from beetles API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_historical_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_historical_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_historical_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_historical_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_historical_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_historical_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_historical_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_historical_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_early_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_early_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_early_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_early_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_early_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_early_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_early_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_early_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_mid_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_mid_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_mid_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_mid_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_mid_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_mid_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_mid_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_mid_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_late_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_late_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_late_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_late_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_late_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_late_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_evap_late_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_evap_late_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_historical_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_historical_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_historical_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_historical_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_historical_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_historical_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_historical_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_historical_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_early_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_early_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_early_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_early_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_early_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_early_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_early_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_early_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_mid_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_mid_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_mid_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_mid_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_mid_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_mid_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_mid_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_mid_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_late_spring&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_late_spring style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_late_summer&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_late_summer style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_late_fall&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_late_fall style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=hydro_runoff_late_winter&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "hydro_runoff_late_winter style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=magt1m_2021_2039&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&dim_variable=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "magt1m_2021_2039 style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=magt1m_2040_2069&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&dim_variable=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "magt1m_2040_2069 style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=magt1m_2070_2099&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&dim_variable=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "magt1m_2070_2099 style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=alfresco_relative_flammability_30yr&styles=climate_impact_reports&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "climate_impact_reports style accessible for alfresco_relative_flammability_30yr map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=alfresco_vegetation_mode_statistic&styles=climate_impact_reports&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "climate_impact_reports style accessible for alfresco_vegetation_mode_statistic map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=beetle_risk&styles=beetle_risk&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_snowpack=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "beetle_risk style accessible for beetle_risk map layer.",
        },
    ],
    "production-fire-tally.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/daily-fire-tally",
            "javascript": "return document.querySelectorAll('#tally .legendlines').length > 5",
            "text": "Statewide daily tally chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/daily-fire-tally",
            "javascript": "return document.querySelectorAll('#tally-zone .legendlines').length > 5",
            "text": "Daily tally by protection chart graph is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/daily-fire-tally",
            "javascript": "return document.querySelectorAll('#tally-year .legendlines').length > 5",
            "text": "Daily tally by year chart is populated.",
        },
    ],
    "arcticeds.org": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/report/{lat}/{lon}",
            "lat_range": [62, 62.5],
            "lon_range": [-156, -153],
            "javascript": "return document.querySelectorAll('.precipitation table td').length > 300",
            "text": "Precipitation section loaded ({lat}, {lon}).",
            "delay": 900,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/report/{lat}/{lon}",
            "lat_range": [62, 62.5],
            "lon_range": [-156, -153],
            "javascript": "return document.querySelectorAll('.pf table td').length > 100",
            "text": "Precipitation frequency section loaded ({lat}, {lon}).",
            "delay": 10,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/report/{lat}/{lon}",
            "lat_range": [62, 62.5],
            "lon_range": [-156, -153],
            "javascript": "return document.querySelectorAll('.temperature table td').length > 100",
            "text": "Temperature section loaded ({lat}, {lon}).",
            "delay": 10,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/report/{lat}/{lon}",
            "lat_range": [62, 62.5],
            "lon_range": [-156, -153],
            "javascript": "return document.querySelectorAll('.temperature-index table td').length > 100",
            "text": "Temperature index section loaded ({lat}, {lon}).",
            "delay": 10,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/report/{lat}/{lon}",
            "lat_range": [62, 62.5],
            "lon_range": [-156, -153],
            "javascript": "return document.querySelectorAll('.permafrost table td').length > 100",
            "text": "Permafrost section loaded ({lat}, {lon}).",
            "delay": 10,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/maps",
            "javascript": "return document.querySelectorAll('#precipitation .leaflet-tile-loaded').length > 20",
            "text": "Precipitation map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=annual_precip_totals_mm&styles=precip_mm_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&id=midcentury_era_precip&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Projected precipitation map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/maps",
            "javascript": "return document.querySelectorAll('#permafrost .leaflet-tile-loaded').length > 20",
            "text": "Permafrost map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=permafrost_beta%3Aobu_pf_extent&styles=&format=image%2Fpng&transparent=true&version=1.3.0&id=pfextent_obu&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Permafrost extent (Obu) map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://arcticeds.org/maps",
            "javascript": "return document.querySelectorAll('#temperature .leaflet-tile-loaded').length > 20",
            "text": "Temperature map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=annual_mean_temp&styles=temp_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&id=midcentury_era_annual_mean_temp&width=256&height=256&crs=EPSG%3A3338&bbox=70586,969097,594874,1493385",
            "text": "Projected mean annual temperature map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=annual_precip_totals_mm&styles=precip_mm_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "precip_mm_historical_era style accessible for annual_precip_totals_mm map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=mean_annual_snowfall_mm&styles=snowfall_mm&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=0&dim_scenario=0&dim_decade=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "snowfall_mm style accessible for mean_annual_snowfall_mm map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=wet_days_per_year&styles=arctic_eds_historical_wet_days_per_year&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_historical_wet_days_per_year style accessible for wet_days_per_year map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=wet_days_per_year&styles=arctic_eds_projected_wet_days_per_year&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_projected_wet_days_per_year style accessible for wet_days_per_year map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=annual_mean_temp&styles=temp_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "temp_historical_era style accessible for annual_mean_temp map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=heating_degree_days_Fdays&styles=arctic_eds_heating_degree_days_historical&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_heating_degree_days_historical style accessible for heating_degree_days_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=heating_degree_days_Fdays&styles=arctic_eds_heating_degree_days_future&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_heating_degree_days_future style accessible for heating_degree_days_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_freezing_index_Fdays&styles=arctic_eds_freezing_index_historical&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_freezing_index_historical style accessible for air_freezing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_freezing_index_Fdays&styles=arctic_eds_freezing_index_future&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_freezing_index_future style accessible for air_freezing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_thawing_index_Fdays&styles=arctic_eds_thawing_index_historical&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_thawing_index_historical style accessible for air_thawing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_thawing_index_Fdays&styles=arctic_eds_thawing_index_future&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_thawing_index_future style accessible for air_thawing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=arctic_eds_gipl_magt1m_nearcentury&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_gipl_magt1m_nearcentury style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=arctic_eds_gipl_magt1m_latecentury&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "arctic_eds_gipl_magt1m_latecentury style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=permafrost_beta%3Ajorgenson_2008_pf_extent_ground_ice_volume&styles=permafrost_beta%3Aground_ice_volume&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "permafrost_beta:ground_ice_volume style accessible for permafrost_beta:jorgenson_2008_pf_extent_ground_ice_volume map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=obu_2018_magt&styles=ground_temperature_arctic_eds&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ground_temperature_arctic_eds style accessible for obu_2018_magt map layer.",
        },
    ],
    "seaiceatlas.org": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://seaiceatlas.org",
            "javascript": "return document.querySelectorAll('#map .leaflet-tile-loaded').length > 20",
            "text": "Sea ice map loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://seaiceatlas.org",
            "click": "#map",
            "click_x_offset": 800,
            "click_y_offset": 100,
            "javascript": "return document.querySelectorAll('.js-line').length > 0",
            "text": "Sea ice chart populated.",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/seaice/point/{lat}/{lon}/",
            "lat_range": [71.50, 73.60],
            "lon_range": [-177.5, -131.41],
            "text": "Sea ice API endpoint JSON is valid.",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://earthmaps.io/seaice/point/{lat}/{lon}?format=csv",
            "lat_range": [71.50, 73.60],
            "lon_range": [-177.5, -131.41],
            "text": "Sea ice API endpoint CSV is valid at {lat}, {lon}.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hsia_arctic_production&styles=hsia&format=image%2Fpng&transparent=true&version=1.3.0&time=%221980-03-01T00%3A00%3A00.000Z%22&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "hsia style accessible for hsia_arctic_production map layer.",
        },
    ],
    "production-wrcc-wind-tool.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/airport-winds",
            "javascript": "return document.querySelectorAll('#map canvas').length > 1",
            "text": "Airport map loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/airport-winds",
            "javascript": "return document.querySelectorAll('#rose g').length > 100",
            "text": "Rose chart populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/airport-winds",
            "javascript": "return document.querySelectorAll('#rose_monthly g').length > 1000",
            "text": "Rose monthly charts populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/airport-winds",
            "javascript": "return document.querySelectorAll('#exceedance_plot g').length > 80",
            "text": "Exceedence chart populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/airport-winds",
            "javascript": "return document.querySelectorAll('#wep_box path').length > 15",
            "text": "Wind energy potential chart populated.",
        },
    ],
    "production-usda-dash.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/gardenhelper",
            "javascript": "return document.querySelectorAll('#tcharts g').length > 100",
            "text": "Growing season chart populated.",
            "delay": 60,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/gardenhelper",
            "click": ".tab:nth-of-type(2)",
            "javascript": "return document.querySelectorAll('#acharts path').length > 1000",
            "text": "Annual minimums chart populated.",
            "delay": 120,
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/gardenhelper",
            "click": ".tab:nth-of-type(3)",
            "javascript": "return document.querySelectorAll('#ccharts .legendlines').length > 10",
            "text": "Growing degree days chart populated.",
            "delay": 60,
        },
    ],
    "alaskawildfires.org": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://alaskawildfires.org",
            "javascript": "return document.querySelectorAll('#map--leaflet-map div').length > 10 || document.querySelectorAll('.intro').length == 0",
            "text": "Wildfire map loaded or inactive.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/alaska-wildfires",
            "javascript": "return document.querySelectorAll('#map--leaflet-map div').length > 10 || document.querySelectorAll('.intro').length == 0",
            "text": "Wildfire map redirects to https://alaskawildfires.org.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Afire_points&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "Fire points map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Afire_polygons&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "Fire polygons map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aviirs_hotspots&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "VIIRS hotspots map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Alightning_strikes&styles=&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=true&srs=EPSG%3A3338&width=256&height=256&crs=EPSG%3A3338&bbox=594874,1493385,1119162,2017673",
            "text": "Lightning strikes map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Apurple_air&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "Purple Air AQI sensors map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aaqi_forecast_6_hrs&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "AQI 6 hour forecast map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aaqi_forecast_12_hrs&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "AQI 12 hour forecast map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aaqi_forecast_24_hrs&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "AQI 24 hour forecast map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/alaska_wildfires/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aaqi_forecast_48_hrs&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=false&crs=EPSG%3A3338&width=256&height=256&bbox=594874,1493385,1119162,2017673",
            "text": "AQI 48 hour forecast map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aspruceadj_3338&styles=alaska_wildfires%3Aspruce_adjective&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=spruceadj_3338&width=256&height=256&crs=EPSG%3A3338&bbox=-453701,444809,70586,969097",
            "text": "Fire danger ratings map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aalaska_landcover_2015&styles=&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=alaska_landcover_2015&width=256&height=256&crs=EPSG%3A3338&bbox=-453701,969097,70586,1493385",
            "text": "Land cover types map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Alightning-monthly-climatology&styles=&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=2015-5-01T00%3A00%3A00Z&id=gridded_lightning&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Historical lightning strikes map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=historical_fire_perimeters&styles=historical_fire_polygon_buckets&format=image%2Fpng&transparent=true&version=1.3&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=historical_fire_perimeters&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Historical fire perimeters map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=alfresco_relative_flammability_30yr&styles=alaska_wildfire_explorer_historical&format=image%2Fpng&transparent=true&version=1.3.0&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=alfresco_relative_flammability_cru_ts40_historical_1950_2008_iem&dim_model=0&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586.06568358204,1493385.882955057,594874.0656835823,2017673.8829550678",
            "text": "Historical modeled flammability map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=alfresco_relative_flammability_30yr&styles=alaska_wildfire_explorer_projected&format=image%2Fpng&transparent=true&version=1.3.0&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=alfresco_relative_flammability_NCAR-CCSM4_rcp85_2070_2099&dim_model=6&dim_scenario=3&width=256&height=256&crs=EPSG%3A3338&bbox=70586.06568358204,1493385.882955057,594874.0656835823,2017673.8829550678",
            "text": "Projected flammability map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=all_boundaries%3Aall_gmus&styles=&format=image%2Fpng&transparent=true&version=1.3.0&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=gmu&dim_model=&dim_scenario=&width=256&height=256&crs=EPSG%3A3338&bbox=-453701.9343164183,969097.8829550534,70586.06568358072,1493385.8829550538",
            "text": "Game Management Units map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=all_boundaries%3Aall_protected_areas&styles=&format=image%2Fpng&transparent=true&version=1.3.0&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=protected_areas&dim_model=&dim_scenario=&width=256&height=256&crs=EPSG%3A3338&bbox=70586.06568358286,969097.882955058,594874.0656835833,1493385.8829550613",
            "text": "Protected Areas map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=all_boundaries%3Aall_fire_zones&styles=&format=image%2Fpng&transparent=true&version=1.3.0&continuousWorld=true&tiled=true&srs=EPSG%3A3338&time=&id=fire_zones&dim_model=&dim_scenario=&width=256&height=256&crs=EPSG%3A3338&bbox=70586.06568358286,969097.882955058,594874.0656835833,1493385.8829550613",
            "text": "Fire Management Units map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/fire/point/{lat}/{lon}",
            "lat_range": [62, 62.5],
            "lon_range": [-156, -153],
            "text": "Fire API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Aaqi_forecast_6_hrs&styles=alaska_wildfires%3Aaqi_forecast&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "alaska_wildfires:aqi_forecast style accessible for alaska_wildfires:aqi_forecast_6_hrs map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Asnow_cover_3338&styles=alaska_wildfires%3Asnow_cover&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "alaska_wildfires:snow_cover style accessible for alaska_wildfires:snow_cover_3338 map layer.",
        },
    ],
    "production22222.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://www.snap.uaf.edu/tools/nwt-climate-explorer",
            "javascript": "return document.querySelectorAll('#minesites-map canvas').length > 1",
            "text": "Location map loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://www.snap.uaf.edu/tools/nwt-climate-explorer",
            "javascript": "return document.querySelectorAll('#my-graph .legendlines').length > 1",
            "text": "Temperature chart populated.",
        },
    ],
    "production-dash-cc.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/community-charts",
            "javascript": "return document.querySelectorAll('#ccharts g').length > 100",
            "text": "Average temperature chart populated.",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://snap.uaf.edu/tools/community-charts/dash/dlCSV?value=AK124",
            "text": "Community charts CSV is valid.",
        },
    ],
    "permafrost-production.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/permafrost",
            "javascript": "return document.querySelectorAll('#weather-plot path.point').length > 3",
            "text": "Permafrost risk chart populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/permafrost",
            "javascript": "return document.querySelectorAll('#community-table tr').length > 1",
            "text": "Permafrost risk table populated.",
        },
    ],
    "windtool.accap.uaf.edu": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#map canvas').length > 1",
            "text": "Location map loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#means_box path.box').length > 5",
            "text": "Monthly wind speed plot populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#rose g').length > 100",
            "text": "Wind speed plot populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#rose_monthly g').length > 1000",
            "text": "Monthly wind speed plot populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#threshold_graph g').length > 100",
            "text": "Modeled wind duration plot populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#future_delta_percentiles g').length > 80",
            "text": "Modeled past and future wind plot populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "http://windtool.accap.uaf.edu/",
            "javascript": "return document.querySelectorAll('#future_rose g').length > 500",
            "text": "Modeled wind speed plot populated.",
        },
    ],
    "living-off-the-land.s3-website-us-west-2.amazonaws.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/living-off-the-land",
            "javascript": "return document.querySelectorAll('#ice-and-snow__map path').length > 100",
            "text": "Ice observations map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=nasa_above%3Awintertemp_2010s_tcc&styles=&format=image%2Fpng&transparent=true&version=1.3&srs=EPSG%3A3338&tiled=true&continuousWorld=true&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Winter temperature (2010) map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/living-off-the-land",
            "javascript": "return document.querySelectorAll('#snowday-fraction-map__map path').length > 80",
            "text": "Snow observations map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=nasa_above%3AOct_snowdayfraction_2010s_tcc_reprojected&styles=&format=image%2Fpng&transparent=true&version=1.3&srs=EPSG%3A3338&tiled=true&continuousWorld=true&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Snow observations (2010) map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/living-off-the-land",
            "javascript": "return document.querySelectorAll('#permafrost-map__map path').length > 150",
            "text": "Permafrost map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=nasa_above%3AJuly_permafrost_2m_2010s_tcc&styles=&format=image%2Fpng&transparent=true&version=1.3&srs=EPSG%3A3338&tiled=true&continuousWorld=true&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Permafrost (2010) map layer accessible.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/living-off-the-land",
            "javascript": "return document.querySelectorAll('#historical-fires__map path').length > 40",
            "text": "Historical fire map loaded.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=alaska_wildfires%3Ahistorical_fire_perimeters&styles=fire_history_70s_2010s&format=image%2Fpng&transparent=true&version=1.3&srs=EPSG%3A3338&tiled=true&continuousWorld=true&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "Historical fires map layer accessible.",
        },
    ],
    "production-swti.eba-spvr3kbd.us-west-2.elasticbeanstalk.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://accap.uaf.edu/tools/statewide-temperature-index",
            "javascript": "return document.querySelectorAll('#daily-index .traces').length > 1",
            "text": "Chart populated.",
        },
        {
            "column": "webapp",
            "type": "csv",
            "url": "https://accap.uaf.edu/tools/statewide-temperature-index/downloads/statewide_temperature_daily_index.csv",
            "text": "CSV is valid.",
        },
    ],
    "fish-and-fire.s3-website-us-west-2.amazonaws.com": [
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/",
            "javascript": "return document.querySelectorAll('#map .leaflet-tile-loaded').length > 15",
            "text": "Location selector map loaded.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/report/fb653a",
            "javascript": "return document.querySelectorAll('#map path').length > 3",
            "text": "Polygon loaded on report page.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/report/fb653a",
            "javascript": "return document.querySelectorAll('#chart .legend .traces').length > 5",
            "text": "Riparian fire index chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/report/fb653a",
            "javascript": "return document.querySelectorAll('#hydro-stats-chart-1 .legend .traces').length > 1",
            "text": "Hydrology stats chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/report/fb653a",
            "javascript": "return document.querySelectorAll('#hydrograph-chart-1 .legend .traces').length > 1",
            "text": "Hydrograph chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/report/fb653a",
            "javascript": "return document.querySelectorAll('#stream-temp-chart-4 .legend .traces').length > 1",
            "text": "Stream temperature chart is populated.",
        },
        {
            "column": "webapp",
            "type": "javascript",
            "url": "https://snap.uaf.edu/tools/fish-and-fire/report/fb653a",
            "javascript": "return document.querySelectorAll('#fish-growth-chart-4 .legend .traces').length > 1",
            "text": "Fish growth chart is populated.",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://gs.earthmaps.io/geoserver/fish_and_fire/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=fish_and_fire%3AAOIs&outputFormat=application%2Fjson&PropertyName=(AOI_Name_,Category)",
            "text": "GeoServer returns valid JSON from shapefile.",
        },
    ],
    "arcticdatascience.org": [
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/cmip6/point/{lat}/{lon}?vars=tas",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "CMIP6 tas API endpoint JSON is valid ({lat}, {lon}).",
            "delay": 90,
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/indicators/cmip6/point/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "CMIP6 indicators API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/temperature_anomalies/point/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Temperature anomalies API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/permafrost/point/gipl/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Permafrost API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/alfresco/flammability/local/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Flammability API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/alfresco/veg_type/local/{lat}/{lon}",
            "lat_range": [62.70, 67.92],
            "lon_range": [-158.50, -144.21],
            "text": "Vegetation type API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/landfastice/point/{lat}/{lon}",
            "lat_range": [71, 71.5],
            "lon_range": [-150, -148],
            "text": "Landfast sea ice extent API endpoint JSON is valid ({lat}, {lon}).",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=alfresco_relative_flammability_30yr&styles=ardac_flammability&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_flammability style accessible for alfresco_relative_flammability_30yr map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=alfresco_vegetation_mode_statistic&styles=ardac_veg_type&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_veg_type style accessible for alfresco_vegetation_mode_statistic map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=beetle_risk&styles=beetle_risk&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_snowpack=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "beetle_risk style accessible for beetle_risk map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=cusp_observations&styles=cusp_permafrost_observed&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3857&bbox=-18924313,7361866,-15584728,11068715",
            "text": "cusp_permafrost_observed style accessible for cusp_observations map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=cusp_observations&styles=cusp_observation_method&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3857&bbox=-18924313,7361866,-15584728,11068715",
            "text": "cusp_observation_method style accessible for cusp_observations map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=degree_days_below_zero_Fdays&styles=ardac_dd_below_0_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_dd_below_0_historical_era style accessible for degree_days_below_zero_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=degree_days_below_zero_Fdays&styles=ardac_dd_below_0_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_dd_below_0_midcentury_era style accessible for degree_days_below_zero_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=degree_days_below_zero_Fdays&styles=ardac_dd_below_0_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_dd_below_0_latecentury_era style accessible for degree_days_below_zero_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=heating_degree_days_Fdays&styles=ardac_dd_below_65_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_dd_below_65_historical_era style accessible for heating_degree_days_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=heating_degree_days_Fdays&styles=ardac_dd_below_65_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_dd_below_65_midcentury_era style accessible for heating_degree_days_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=heating_degree_days_Fdays&styles=ardac_dd_below_65_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_dd_below_65_latecentury_era style accessible for heating_degree_days_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=astergdem_min_max_avg&styles=elevation_min&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "elevation_min style accessible for astergdem_min_max_avg map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=astergdem_min_max_avg&styles=elevation_avg&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "elevation_avg style accessible for astergdem_min_max_avg map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=astergdem_min_max_avg&styles=elevation_max&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "elevation_max style accessible for astergdem_min_max_avg map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=era5_4km_daily_t2_min&styles=ardac_t2_min_daily&format=image%2Fpng&transparent=true&version=1.3.0&time=1971-01-23T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_t2_min_daily style accessible for era5_4km_daily_t2_min map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=era5_4km_daily_rainnc_sum&styles=ardac_rainnc_sum_daily&format=image%2Fpng&transparent=true&version=1.3.0&time=1986-10-10T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_rainnc_sum_daily style accessible for era5_4km_daily_rainnc_sum map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=era5_4km_daily_t2_max&styles=ardac_t2_max_daily&format=image%2Fpng&transparent=true&version=1.3.0&time=1991-06-21T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_t2_max_daily style accessible for era5_4km_daily_t2_max map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=era5_4km_daily_wspd10_max&styles=ardac_wspd10_max_daily&format=image%2Fpng&transparent=true&version=1.3.0&time=2020-12-22T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_wspd10_max_daily style accessible for era5_4km_daily_wspd10_max map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_evspsbl&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=226&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_evspsbl style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_freezing_index_Fdays&styles=ardac_freezing_index_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_freezing_index_historical_era style accessible for air_freezing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_freezing_index_Fdays&styles=ardac_freezing_index_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_freezing_index_midcentury_era style accessible for air_freezing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_freezing_index_Fdays&styles=ardac_freezing_index_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_freezing_index_latecentury_era style accessible for air_freezing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_evap_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_evap_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_evap_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_evap_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_evap_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_evap_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_glacier_melt_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_glacier_melt_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_glacier_melt_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_glacier_melt_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_glacier_melt_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_glacier_melt_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_iwe_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_iwe_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_iwe_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_iwe_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_iwe_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_iwe_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_swe_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_swe_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_swe_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_swe_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_swe_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_swe_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_runoff_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_runoff_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_runoff_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_runoff_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_runoff_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_runoff_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm1_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm1_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm1_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm1_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm1_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm1_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm2_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm2_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm2_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm2_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm2_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm2_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm3_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm3_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm3_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm3_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_sm3_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sm3_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_snow_melt_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_snow_melt_historical_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_snow_melt_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_snow_melt_midcentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hydrology&styles=ardac_snow_melt_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_snow_melt_latecentury_era style accessible for hydrology map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_cd&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_cd style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_cdd&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_cdd style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_csdi&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_csdi style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_cwd&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_cwd style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_dw&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_dw style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_dw_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=0&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_dw_historical_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_dw_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_dw_midcentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_dw_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_dw_latecentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_ftc_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=0&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_ftc_historical_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_ftc_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_ftc_midcentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_ftc_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_ftc_latecentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_hd&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_hd style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_r10mm&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_r10mm style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_rx1day&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_rx1day style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_rx1day_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=0&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_rx1day_historical_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_rx1day_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_rx1day_midcentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_rx1day_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_rx1day_latecentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_rx5day&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_rx5day style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_su&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_su style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_su_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=0&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_su_historical_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_su_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_su_midcentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_indicators_cf_wms&styles=ardac_indicator_su_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=12&dim_scenario=4&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_indicator_su_latecentury_era style accessible for cmip6_indicators_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ncar12km_indicators_era_summaries&styles=ardac_indicator_wsdi&format=image%2Fpng&transparent=true&version=1.3.0&dim_era=0&dim_model=0&dim_scenario=0&dim_stat=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_indicator_wsdi style accessible for ncar12km_indicators_era_summaries map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ardac_beaufort_daily_slie&styles=ardac_daily_slie&format=image%2Fpng&transparent=true&version=1.3.0&time=2000-06-01T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_daily_slie style accessible for ardac_beaufort_daily_slie map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ardac_chukchi_daily_slie&styles=ardac_daily_slie&format=image%2Fpng&transparent=true&version=1.3.0&time=2000-06-01T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_daily_slie style accessible for ardac_chukchi_daily_slie map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_psl&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_psl style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_ts&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_ts style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_permafrost_base_earlycentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_permafrost_base_earlycentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_permafrost_top_earlycentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_permafrost_top_earlycentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_permafrost_base_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_permafrost_base_midcentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_permafrost_top_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_permafrost_top_midcentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_permafrost_base_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_permafrost_base_latecentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_permafrost_top_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_permafrost_top_latecentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_magt3m_earlycentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_magt3m_earlycentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_magt3m_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_magt3m_midcentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_magt3m_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_magt3m_latecentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_talikthickness_earlycentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_talikthickness_earlycentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_talikthickness_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_talikthickness_midcentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=crrel_gipl_outputs_nc_wms&styles=ardac_talikthickness_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=1&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_talikthickness_latecentury_era style accessible for crrel_gipl_outputs_nc_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_pr&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=226&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_pr style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_downscaled_pr_v2_wms&styles=ardac_pr&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=0&dim_scenario=0&dim_year=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_pr style accessible for cmip6_downscaled_pr_v2_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=dot_precip&styles=ardac_pf&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_duration=3&dim_era=0&dim_interval=100&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_pf style accessible for dot_precip map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_siconc&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=8&dim_scenario=0&time=73&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_siconc style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=hsia_arctic_production&styles=ardac_sea_ice_concentration&format=image%2Fpng&transparent=true&version=1.3.0&time=1850-03-01T00%3A00%3A00.000Z&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_sea_ice_concentration style accessible for hsia_arctic_production map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_prsn&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=8&dim_scenario=0&time=73&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_prsn style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_snw&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=8&dim_scenario=0&time=73&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_snw style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_rsds&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=6&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_rsds style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_rlds&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=6&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_rlds style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_clt&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=6&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_clt style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_tasmax&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&time=18458&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_tasmax style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_tasmin&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&time=18458&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_tasmin style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_downscaled_tasmax_v2_wms&styles=ardac_tasmax&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&dim_year=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_tasmax style accessible for cmip6_downscaled_tasmax_v2_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_downscaled_tasmin_v2_wms&styles=ardac_tasmin&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=1&dim_scenario=0&dim_year=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_tasmin style accessible for cmip6_downscaled_tasmin_v2_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=ardac_beaufort_landfast_sea_ice_mmm&styles=ardac_landfast_ice_MMM&format=image%2Fpng&transparent=true&version=1.3.0&dim_month=0&dim_era=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_landfast_ice_MMM style accessible for ardac_beaufort_landfast_sea_ice_mmm map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_tas&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=4&dim_scenario=0&time=18458&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_tas style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_thawing_index_Fdays&styles=ardac_thawing_index_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_thawing_index_historical_era style accessible for air_thawing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_thawing_index_Fdays&styles=ardac_thawing_index_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_thawing_index_midcentury_era style accessible for air_thawing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=air_thawing_index_Fdays&styles=ardac_thawing_index_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_thawing_index_latecentury_era style accessible for air_thawing_index_Fdays map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=wet_days_per_year&styles=ardac_wdpy_historical_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=0&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_wdpy_historical_era style accessible for wet_days_per_year map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=wet_days_per_year&styles=ardac_wdpy_midcentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=2&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_wdpy_midcentury_era style accessible for wet_days_per_year map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=wet_days_per_year&styles=ardac_wdpy_latecentury_era&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=2&width=256&height=256&crs=EPSG%3A3338&bbox=70586,1493385,594874,2017673",
            "text": "ardac_wdpy_latecentury_era style accessible for wet_days_per_year map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_sfcWind&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_sfcWind style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_uas&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_uas style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://maps.earthmaps.io/rasdaman/ows?service=WMS&request=GetMap&layers=cmip6_monthly_cf_wms&styles=ardac_vas&format=image%2Fpng&transparent=true&version=1.3.0&dim_model=3&dim_scenario=0&time=18489&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac_vas style accessible for cmip6_monthly_cf_wms map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=ardac%3Acmip6_mask&styles=ardac%3Acmip6_mask&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3572&bbox=-2000000,-2000000,2000000,2000000",
            "text": "ardac:cmip6_mask style accessible for ardac:cmip6_mask map layer.",
        },
    ],
    "powlandslides.org": [
        {
            "column": "webapp",
            "type": "json",
            "url": "https://api.powlandslides.org/landslide/AK91",
            "text": "Landslide risk API endpoint JSON is valid.",
        },
    ],
    "futurehydrology.org": [
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/conus_hydrology/hydroviz/50563",
            "text": "CONUS API endpoint JSON is valid.",
            "delay": 60,
        },
        {
            "column": "webapp",
            "type": "json",
            "url": "https://earthmaps.io/arctic_hydrology/hydroviz/81017973",
            "text": "Alaska API endpoint JSON is valid.",
            "delay": 60,
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=hydrology%3Ahuc8_conus_stats_simplified&styles=hydrology%3Ahydroviz-choropleth&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3857&bbox=-13914936,2875745,-7347086,6274861",
            "text": "hydrology:hydroviz-choropleth style accessible for hydrology:huc8_conus_stats_simplified map layer.",
        },
        {
            "column": "webapp",
            "type": "url",
            "url": "https://gs.earthmaps.io/geoserver/wms?service=WMS&request=GetMap&layers=hydrology%3Aarctic_rivers_watersheds_stats_simplified_v2&styles=hydrology%3Ahydroviz-choropleth&format=image%2Fpng&transparent=true&version=1.3.0&width=256&height=256&crs=EPSG%3A3857&bbox=-18924313,7361866,-15584728,11068715",
            "text": "hydrology:hydroviz-choropleth style accessible for hydrology:arctic_rivers_watersheds_stats_simplified_v2 map layer.",
        },
    ],
}


def processCoords(test):
    if "lat_range" not in test or "lon_range" not in test:
        return test

    if "arcticeds.org" in test["url"]:
        if not hasattr(processCoords, "arcticeds_coords"):
            lat_range = test["lat_range"]
            lon_range = test["lon_range"]
            processCoords.arcticeds_coords = {
                "lat": round(random.uniform(lat_range[0], lat_range[1]), 2),
                "lon": round(random.uniform(lon_range[0], lon_range[1]), 2),
            }
        coords = processCoords.arcticeds_coords
    else:
        lat_range = test["lat_range"]
        lon_range = test["lon_range"]
        coords = {
            "lat": round(random.uniform(lat_range[0], lat_range[1]), 2),
            "lon": round(random.uniform(lon_range[0], lon_range[1]), 2),
        }

    test["url"] = test["url"].format(**coords)
    test["text"] = test["text"].format(**coords)
    return test


def javascriptTest(test):
    try:
        delay = test.get("delay", 20)
        driver.get(test["url"])
        time.sleep(delay)

        if "click" in test:
            element = driver.find_element(By.CSS_SELECTOR, test["click"])

            if "click_x_offset" in test and "click_y_offset" in test:
                driver.execute_script("arguments[0].scrollIntoView();", element)
                actions.move_to_element_with_offset(
                    element, test["click_x_offset"], test["click_y_offset"]
                ).click().perform()
            else:
                element.click()

            time.sleep(delay)

        return driver.execute_script(test["javascript"])

    except Exception:
        return False


def csvTest(test):
    try:
        timeout = test.get("timeout", DEFAULT_REQUEST_TIMEOUT)
        response = session.get(test["url"], timeout=timeout)

        if response.status_code != 200:
            return False

        no_metadata = []
        for row in re.split("\r?\n", response.text):
            if len(row) > 0 and row[0] != "#":
                no_metadata.append(row)

        reader = csv.reader(no_metadata)
        next(reader)
        return True

    except Exception:
        return False


def jsonTest(test):
    try:
        timeout = test.get("timeout", DEFAULT_REQUEST_TIMEOUT)
        response = session.get(test["url"], timeout=timeout)

        if response.status_code != 200:
            return False

        response.json()
        return True

    except Exception:
        return False


def urlTest(test):
    try:
        timeout = test.get("timeout", DEFAULT_REQUEST_TIMEOUT)
        response = session.get(test["url"], timeout=timeout)
        return response.status_code == 200
    except Exception:
        return False


for machine in tests.keys():
    colors = {}
    messages = {}

    for test in tests[machine]:
        column = test["column"]

        if column not in colors:
            colors[column] = "green"
            messages[column] = ""

        test = processCoords(test)

        success = False

        if test["type"] == "javascript":
            success = javascriptTest(test)
        elif test["type"] == "json":
            success = jsonTest(test)
        elif test["type"] == "csv":
            success = csvTest(test)
        elif test["type"] == "url":
            success = urlTest(test)

        if success:
            messages[column] += "&green " + test["text"] + "\n"
        else:
            colors[column] = "red"
            messages[column] += "&red " + test["text"] + "\n"

    for column in colors.keys():
        date = subprocess.check_output(["date"]).decode("ascii")
        status = "status {}.{} {} {}\n{}".format(
            machine, column, colors[column], date, messages[column]
        )
        subprocess.call([xymon, xymsrv, status])

driver.quit()

