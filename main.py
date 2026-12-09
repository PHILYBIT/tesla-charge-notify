import os
import json
import requests
import subprocess

# Define all the stuff
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
refresh_token = os.getenv("REFRESH_TOKEN")
