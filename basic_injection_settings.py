from solmate_sdk import LocalSolMateAPIClient
from local_creds import load_local_credentials

serial, password, uri = load_local_credentials()

client = LocalSolMateAPIClient(serial, uri=uri)
client.quickstart(password=password)

def print_settings(settings):
    print(f"  Minimum injection:          {settings['user_minimum_injection']} W")
    print(f"  Maximum injection:          {settings['user_maximum_injection']} W")
    print(f"  Minimum battery percentage: {settings['user_minimum_battery_percentage']} %")

print("\nCurrent injection settings:")
settings = client.get_injection_settings()
print_settings(settings)

print("\nEnter new values (press Enter to keep current value):")

raw = input(f"  Minimum injection [{settings['user_minimum_injection']} W]: ").strip()
new_min_injection = int(raw) if raw else None

raw = input(f"  Maximum injection [{settings['user_maximum_injection']} W]: ").strip()
new_max_injection = int(raw) if raw else None

raw = input(f"  Minimum battery percentage [{settings['user_minimum_battery_percentage']} %]: ").strip()
new_min_battery = int(raw) if raw else None

if new_min_injection is not None and new_min_injection != settings['user_minimum_injection']:
    client.set_min_injection(new_min_injection)
    print(f"  Minimum injection set to {new_min_injection} W.")

if new_max_injection is not None and new_max_injection != settings['user_maximum_injection']:
    client.set_max_injection(new_max_injection)
    print(f"  Maximum injection set to {new_max_injection} W.")

if new_min_battery is not None and new_min_battery != settings['user_minimum_battery_percentage']:
    client.set_min_battery_percentage(new_min_battery)
    print(f"  Minimum battery percentage set to {new_min_battery} %.")

print("\nUpdated injection settings:")
print_settings(client.get_injection_settings())
