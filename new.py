import requests

# BAD: "https://my-service-xyz.run.app/" or "https://my-service-xyz.run.app/api"
# GOOD:
CLOUD_RUN_BASE_URL = "https://my-service-xyz.run.app" 

# Request the OIDC Token with the explicit audience
token_url = f"http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/identity?audience={CLOUD_RUN_BASE_URL}"
token_headers = {"Metadata-Flavor": "Google"}

oidc_token = requests.get(token_url, headers=token_headers).text

# Send the request
response = requests.get(f"{CLOUD_RUN_BASE_URL}/your-endpoint", headers={"Authorization": f"Bearer {oidc_token}"})
print(response.status_code)
