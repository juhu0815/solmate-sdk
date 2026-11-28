from solmate_sdk import LocalSolMateAPIClient
from local_creds import load_local_credentials

serial, password, uri = load_local_credentials()

client = LocalSolMateAPIClient(serial, uri=uri)
client.quickstart(password=password)
print("Refmeters:", client.request("list_refmeters", {}))
