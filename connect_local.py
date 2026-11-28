from solmate_sdk import LocalSolMateAPIClient
from local_creds import load_local_credentials

serial, password, uri = load_local_credentials()

client = LocalSolMateAPIClient(serial, uri=uri)
client.quickstart(password=password)
print("Live values:", client.get_live_values())
print("Online:", client.check_online())
print("API info:", client.request("get_api_info", {}))
