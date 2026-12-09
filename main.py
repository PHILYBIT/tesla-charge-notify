import os
import json
import requests
import subproccess

# Define all the stuff
ClientID = os.getenv("CLIENT_ID")
ClientSecret = os.getenv("CLIENT_SECRET")
RefreshToken = os.getenv("REFRESH_TOKEN")
