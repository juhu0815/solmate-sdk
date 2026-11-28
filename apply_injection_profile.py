from solmate_sdk import LocalSolMateAPIClient
from websockets.exceptions import ConnectionClosedError
from local_creds import load_local_credentials

serial, password, uri = load_local_credentials()

client = LocalSolMateAPIClient(serial, uri=uri)
client.quickstart(password=password)


def fetch_profiles():
    try:
        return client.get_injection_profiles()["injection_profiles"]
    except ConnectionClosedError:
        client.quickstart()
        return client.get_injection_profiles()["injection_profiles"]


def print_profiles(profiles):
    for i, profile_id in enumerate(profiles):
        name = profiles[profile_id].get("name", profile_id)
        active_marker = " [ACTIVE]" if profiles[profile_id].get("active") else ""
        print(f"  {i + 1}. {name}{active_marker}")
    print("  q. Quit\n")


# --- Main loop ---

while True:
    profiles = fetch_profiles()
    profile_ids = list(profiles.keys())

    print("\n=== Injection Profiles ===\n")
    print_profiles(profiles)

    choice = input("Select profile to activate: ").strip().lower()

    if choice == "q":
        print("Bye.")
        break

    if not choice.isdigit() or not (1 <= int(choice) <= len(profile_ids)):
        print("  Invalid choice.")
        continue

    profile_id = profile_ids[int(choice) - 1]
    name = profiles[profile_id].get("name", profile_id)

    if profiles[profile_id].get("active"):
        print(f"  '{name}' is already the active profile.")
        continue

    try:
        client.apply_injection_profile(profile_id)
    except ConnectionClosedError:
        client.quickstart()
        client.apply_injection_profile(profile_id)

    print(f"  '{name}' activated.")
