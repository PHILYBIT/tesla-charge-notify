import os
import requests
import subprocess

# Load environment variables
CLIENT_ID = os.getenv("CLIENT_ID")
refresh_token = os.getenv("REFRESH_TOKEN")
VIN = os.getenv("VIN")

response = requests.post(
    "https://fleet-auth.prd.vn.cloud.tesla.com/oauth2/v3/token",
    data={
        "grant_type": "refresh_token",
        "client_id": CLIENT_ID,
        "refresh_token": refresh_token,
    },
    timeout=10
)
response.raise_for_status()

# define the new refresh token and access token
refresh_token = response.json()["refresh_token"]
access_token = response.json()["access_token"]

# update github with the new refresh token
subprocess.run(["gh", "secret", "set", "REFRESH_TOKEN"], input=refresh_token, text=True, check=True)

mobile_enabled = requests.get(
    f"https://fleet-api.prd.na.vn.cloud.tesla.com/api/1/vehicles/{VIN}/mobile_enabled",
    headers={"Authorization": f"Bearer {access_token}"},
    timeout=10
)
mobile_enabled.raise_for_status()
print("MOBILE ENABLED:", mobile_enabled.status_code, mobile_enabled.text)

# wake up the car
headers = {
    "Authorization": f"Bearer {access_token}",
}
wake = requests.post(
    f"https://fleet-api.prd.na.vn.cloud.tesla.com/api/1/vehicles/{VIN}/wake_up",
    headers=headers,
    timeout=30
)

if wake.status_code != 200:
    print(wake.status_code)
    print(wake.text)
    raise SystemExit("Tesla wake request failed")

# check if car is charging
headers = {
    "Authorization": f"Bearer {access_token}",
}
check_charging = requests.get(
    f"https://fleet-api.prd.na.vn.cloud.tesla.com/api/1/vehicles/{VIN}/vehicle_data",
    headers=headers,
    timeout=10
)

if check_charging.status_code != 200:
    print(check_charging.status_code)
    print(check_charging.text)
    raise SystemExit("Tesla GET request failed")

charging_state = check_charging.json()["response"]["charge_state"]["charging_state"]

# notify if car is not charging via ntfy
if  charging_state in ("Disconnected", "Stopped") :
    requests.post(
        "https://ntfy.sh/L47GZOWSf1e8bXdn",
        data="⚠️ the tesla isn't charging!"
    )
else:
    requests.post(
        "https://ntfy.sh/L47GZOWSf1e8bXdn",
        data=f"✅ the tesla charging status is {charging_state} (also this works)"
    )