# SolMate WebSocket API

> **Note:** This API is not versioned and routes may change in the future. Every request must include an ongoing `id` to identify the message, a `route`, and a `data` dictionary.

**Protocol:** WebSocket
**Local URI:** `ws://<ip>:9124`
**Cloud URI:** `wss://sol.eet.energy:9124`

---

## Request / Response Format

Each message is a JSON object with three fields:
- `id` — an incrementing integer to match responses to requests
- `route` — the name of the endpoint to call (e.g. `"get_solmate_info"`)
- `data` — a dictionary of parameters (empty `{}` if the route takes no parameters)

```json
// Request: call get_solmate_info with no parameters
{ "id": 1, "route": "get_solmate_info", "data": {} }

// Successful response
{ "data": { "version": "1.2.3", "ip": "192.168.0.46" } }

// Error response
{ "error": "unknown route" }
```

---

## Routes

### Information & Status

#### `get_api_info`
Show usage and route descriptions of the API.

**Request:** no parameters

**Response:** this documentation

---

#### `get_solmate_info`
Get firmware version and IP address of the SolMate.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `version` | string | Installed firmware version |
| `ip` | string | Current IP address |

---

#### `live_values`
Get current live measurements.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `pv_power` | float | Solar panel output in Watts |
| `inject_power` | float | Power injected to household in Watts |
| `battery_state` | float | Battery charge level (0–1) |
| `battery_flow` | float | Battery charge/discharge in Watts. Positive = charging, negative = discharging |
| `temperature` | float | Device temperature in °C |
| `timestamp` | string | ISO 8601 timestamp |

---

#### `get_grid_mode`
Check whether the SolMate is in on-grid or off-grid mode.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `mode` | string | `"on_grid"` or `"off_grid"` |

---

#### `sync_extra_info`
Returns filtered storage data plus additional runtime/system context. Primarily used by SolConn for periodic server sync.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `immediate` | bool | Trigger an immediate sync |

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `storage` | object | Key/value store entries (e.g. country code, postcode) |
| `additional_info` | object | Battery type, deployment rings, disk usage |
| `not_running_services` | array | List of services that are not running |

---

### User Settings

#### `get_user_settings`
Get user profile settings.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `user_nickname` | string | Display name |
| `country_code` | string | Country code (e.g. `"AT"`) |
| `postcode` | string | Postal code |
| `updated_at` | string | ISO 8601 timestamp of last update |

---

### Injection Settings

#### `get_injection_settings`
Get current injection limits.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `user_minimum_injection` | int | Minimum injection in Watts |
| `user_maximum_injection` | int | Maximum injection in Watts |
| `user_minimum_battery_percentage` | int | Minimum battery % before injection stops |

---

#### `set_user_minimum_injection`
Set the minimum injection power.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `injection` | int | Watts, must be ≤ 200 |

**Response:** `{ "success": true }`

---

#### `set_user_maximum_injection`
Set the maximum injection power.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `injection` | int | Watts, must be ≤ 800 |

**Response:** `{ "success": true }`

---

#### `set_user_minimum_battery_percentage`
Set the minimum battery percentage below which injection is stopped.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `battery_percentage` | int | Percentage (0–100) |

**Response:** `{ "success": true }`

---

#### `set_user_defined_injection`
Set injection values for all 96 quarter-hour slots of the day.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `values` | int[96] | Injection in Watts per quarter-hour slot, each value in range [0, 800] |

**Response:** `{ "success": true }`

---

### Boost Injection

#### `get_boost_injection`
Get the current temporary boost injection settings.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `set_time` | int | Configured boost duration in seconds |
| `remaining_time` | int | Remaining boost time in seconds |
| `set_wattage` | int | Configured boost power in Watts |
| `actual_wattage` | int | Actual injected power in Watts (may differ slightly due to inverter inaccuracies) |

---

#### `set_boost_injection`
Activate a temporary boost injection for a fixed duration.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `set_time` | int | Duration in seconds |
| `set_wattage` | int | Power in Watts |

**Response:** `{ "success": true }`

---

### Injection Profiles

#### `get_injection_profiles`
Get all stored injection profiles.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `injection_profiles` | object | Map of profile ID → profile object |
| `injection_profiles_timestamp` | string | ISO 8601 timestamp of last update |

Each profile object:
| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Display name |
| `min` | float[24] | Minimum injection per hour, normalized [0, 1] |
| `max` | float[24] | Maximum injection per hour, normalized [0, 1] |
| `active` | bool | Whether this profile is currently active |
| `protected` | bool | Whether this profile can be modified |

---

#### `set_injection_profiles`
Overwrite all injection profiles on the SolMate. Only applied if the timestamp is newer than the one stored on the device.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `injection_profiles` | object | Map of profile ID → profile object (same structure as above) |
| `injection_profiles_timestamp` | string | ISO 8601 timestamp, must be newer than current device timestamp |

**Response:** `{ "success": true }`

---

#### `apply_injection_profile`
Activate a specific injection profile by ID.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Profile ID to activate |

**Response:** `{ "success": true }`

---

### CAM Switch Override

#### `get_cam_switch_override`
Get the persistent CAM (grid/offgrid) switch override.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `mode` | string\|null | `null`, `"ongrid"`, `"standby"`, or `"offgrid"` |

---

#### `set_cam_switch_override`
Set the persistent CAM switch override.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `mode` | string\|null | `null`, `"ongrid"`, `"standby"`, or `"offgrid"` |

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `success` | bool | |
| `mode` | string\|null | The mode that was set |

---

### Reference Meters

#### `list_refmeters`
List all configured reference meters.

**Request:** no parameters

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `refmeters` | array | List of reference meter objects |

Each reference meter object:
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier |
| `name` | string | Display name |
| `model_name` | string | Human-readable model name |
| `model_code` | string | Machine-readable model code (e.g. `"shelly3em"`) |
| `phases` | int[] | Configured phases (e.g. `[1, 2, 3]`) |
| `has_data` | bool | Whether the meter is currently providing data |
| `ip_address` | string | IP address of the meter |

---

#### `add_refmeter`
Add a reference meter.

**Request:**
| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `model_code` | string | Yes | e.g. `"shelly3em"` |
| `name` | string | Yes | Display name |
| `phase` | int | No | Phase number |
| `ip_address` | string | No | IP address of the meter |

**Response:** `{ "success": true }`

---

#### `remove_refmeter`
Remove a reference meter by ID.

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | ID of the meter to remove |

**Response:** `{ "success": true }`

---

### System

#### `reset_controllers`
Perform a full reset of all controllers. SM2 only.

**Request:** no parameters

**Response:** `{ "success": true }`

---

### Cloud-only

#### `logs`
Get historical pv power, battery state and injection power for a given timeframe. **Only available on the cloud server.**

**Request:**
| Field | Type | Description |
|-------|------|-------------|
| `timeframes` | array | List of timeframe objects |

Each timeframe object:
| Field | Type | Description |
|-------|------|-------------|
| `start` | string | ISO 8601 start datetime |
| `end` | string | ISO 8601 end datetime |
| `resolution` | int | Number of 15-minute slots to average. `1` = highest accuracy |

**Response:**
| Field | Type | Description |
|-------|------|-------------|
| `logs` | array | List of log entries per timeframe |

Each log entry:
| Field | Type | Description |
|-------|------|-------------|
| `start` | string | ISO 8601 start datetime |
| `end` | string | ISO 8601 end datetime |
| `pv_power` | float[] | PV power values in Watts |
| `battery_state` | float[] | Battery state values |
| `inject_power` | float[] | Injection power values in Watts |
