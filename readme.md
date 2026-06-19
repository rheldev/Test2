Alternatively, check via the metadata server in Python:

Python
import requests
meta_url = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/email"
headers = {"Metadata-Flavor": "Google"}
print("Active Service Account:", requests.get(meta_url, headers=headers).text)
Ensure this email matches the service account you granted the roles/run.invoker role to.

Step 2: Fetch the OIDC Token in Python
Because Cloud Run is private, standard requests will be rejected with a 403 Forbidden error. You must programmatically request an OpenID Connect (OIDC) token from the GKE node's metadata server, setting the Audience (aud) to your exact Cloud Run service URL.

Copy and run this script in a notebook cell:

Python
import requests

# 1. Define your private Cloud Run Service URL
CLOUD_RUN_URL = "https://your-service-hash-ew.a.run.app" 

# 2. Query the GKE local metadata server for an OIDC token
# The 'audience' parameter MUST exactly match your Cloud Run URL
metadata_token_url = f"http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/identity?audience={CLOUD_RUN_URL}"
metadata_headers = {"Metadata-Flavor": "Google"}

try:
    token_response = requests.get(metadata_token_url, headers=metadata_headers)
    token_response.raise_for_status()
    oidc_token = token_response.text
    print("✅ Successfully generated OIDC token.")
except Exception as e:
    print(f"❌ Failed to get token. Ensure Workload Identity is configured: {e}")
Step 3: Execute the Connectivity Test
Now, use the generated token to make the actual API call to Cloud Run over your VPC network.

Python
# 3. Add the token to the Authorization header and hit Cloud Run
request_headers = {
    "Authorization": f"Bearer {oidc_token}"
}

try:
    print(f"Sending request to {CLOUD_RUN_URL}...")
    response = requests.get(CLOUD_RUN_URL, headers=request_headers, timeout=10)
    
    print(f"\nStatus Code: {response.status_code}")
    print("Response Body:")
    print(response.text[:500]) # Print first 500 characters of the response
    
except requests.exceptions.Timeout:
    print("❌ Request Timed Out. This points to a NETWORK/VPC routing issue (Firewall, VPC egress, or Ingress settings).")
except Exception as e:
    print(f"❌ Connection failed: {e}")
