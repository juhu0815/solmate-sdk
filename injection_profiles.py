from solmate_sdk import LocalSolMateAPIClient
from solmate_sdk.utils import DATETIME_FORMAT_INJECTION_PROFILES
from websockets.exceptions import ConnectionClosedError
from local_creds import load_local_credentials
import datetime

serial, password, uri = load_local_credentials()

client = LocalSolMateAPIClient(serial, uri=uri)
client.quickstart(password=password)


def print_profile_details(profile, profile_id):
    name = profile.get("name", profile_id)
    active = "Yes" if profile.get("active") else "No"
    protected = "Yes" if profile.get("protected") else "No"
    print(f"\n  Name:      {name}")
    print(f"  Active:    {active}")
    print(f"  Protected: {protected}\n")
    print(f"  {'Hour':<8} {'Min %':>7} {'Max %':>7}")
    print(f"  {'-'*26}")
    for hour in range(24):
        min_pct = round(profile["min"][hour] * 100, 1)
        max_pct = round(profile["max"][hour] * 100, 1)
        print(f"  {hour:02d}:00    {min_pct:>6.1f}%  {max_pct:>6.1f}%")


def edit_profile(profile, profiles, profile_id):
    if profile.get("protected"):
        print("\n  This profile is protected and cannot be edited.")
        return False

    print(f"\nEditing '{profile.get('name', profile_id)}' — press Enter to keep current value.")
    print("Values are entered as percentage (0–100).\n")

    new_min = list(profile["min"])
    new_max = list(profile["max"])
    changed = False

    for hour in range(24):
        cur_min = round(profile["min"][hour] * 100, 1)
        cur_max = round(profile["max"][hour] * 100, 1)

        raw = input(f"  {hour:02d}:00  Min [{cur_min}%]: ").strip()
        if raw:
            new_min[hour] = round(float(raw) / 100, 4)
            changed = True

        raw = input(f"  {hour:02d}:00  Max [{cur_max}%]: ").strip()
        if raw:
            new_max[hour] = round(float(raw) / 100, 4)
            changed = True

    if changed:
        profiles[profile_id]["min"] = new_min
        profiles[profile_id]["max"] = new_max
        timestamp = datetime.datetime.now().strftime(DATETIME_FORMAT_INJECTION_PROFILES)
        try:
            client.set_injection_profiles(profiles, timestamp)
        except ConnectionClosedError:
            print("  Connection timed out, reconnecting...")
            client.quickstart()
            client.set_injection_profiles(profiles, timestamp)
        print(f"\n  Profile '{profile.get('name', profile_id)}' updated.")
    else:
        print("\n  No changes made.")

    return changed


# --- Main loop ---

while True:
    try:
        result = client.get_injection_profiles()
    except ConnectionClosedError:
        client.quickstart()
        result = client.get_injection_profiles()
    profiles = result["injection_profiles"]
    profile_ids = list(profiles.keys())

    print("\n=== Injection Profiles ===\n")
    for i, profile_id in enumerate(profile_ids):
        name = profiles[profile_id].get("name", profile_id)
        active_marker = " [ACTIVE]" if profiles[profile_id].get("active") else ""
        print(f"  {i + 1}. {name}{active_marker}")
    print("  q. Quit\n")

    choice = input("Select profile: ").strip().lower()

    if choice == "q":
        print("Bye.")
        break

    if not choice.isdigit() or not (1 <= int(choice) <= len(profile_ids)):
        print("  Invalid choice.")
        continue

    profile_id = profile_ids[int(choice) - 1]
    profile = profiles[profile_id]

    print_profile_details(profile, profile_id)

    if input("\nEdit this profile? (y/N): ").strip().lower() == "y":
        edit_profile(profile, profiles, profile_id)
