# ScreenLogic Pump Control

A Home Assistant custom integration that adds **pump speed (RPM/GPM) control** to Pentair pool systems using the ScreenLogic protocol adapter.

The core [ScreenLogic integration](https://www.home-assistant.io/integrations/screenlogic/) provides read-only pump data (status, watts, RPM). This integration extends it by implementing the `SetPumpSpeed` protocol command (message code 12586), allowing you to change pump preset speeds directly from Home Assistant.

## Features

- RPM/GPM slider entities for each pump preset circuit
- Resolves circuit names from the controller (e.g., "Pool Pump RPM", "Waterfall 1 Pump RPM")
- Piggybacks on the core ScreenLogic integration's gateway connection (no extra connections to the adapter)
- Works with VS, VF, and VSF pump types

## Requirements

- Home Assistant 2024.1.0 or later
- The core [ScreenLogic](https://www.home-assistant.io/integrations/screenlogic/) integration must be set up and connected to your Pentair ScreenLogic adapter
- Pentair IntelliTouch, EasyTouch, or IntelliCenter controller with variable speed pumps

## Installation

### HACS (recommended)

1. Open HACS in Home Assistant
2. Click the three dots menu in the top right and select **Custom repositories**
3. Add this repository URL with category **Integration**
4. Search for "ScreenLogic Pump Control" and install it
5. Restart Home Assistant

### Manual

1. Copy the `custom_components/screenlogic_pump_control` folder to your Home Assistant `config/custom_components/` directory
2. Restart Home Assistant

## Setup

1. Go to **Settings > Devices & Services > Add Integration**
2. Search for "ScreenLogic Pump Control"
3. Click **Submit** (no configuration needed -- it automatically finds the core ScreenLogic integration)

## How it works

This integration discovers all variable speed pumps and their circuit presets from the existing ScreenLogic gateway data. For each pump preset that has an assigned circuit, it creates a number entity with a slider to control the speed.

The `SetPumpSpeed` command (protocol message 12586) takes:
- Controller index (always 0)
- Pump index (0-7)
- Preset index (0-7, the index into the pump's preset array)
- Speed value (RPM: 400-3450, GPM: 15-130)
- Speed type flag (1 = RPM, 0 = GPM)

### Protocol details

The ScreenLogic protocol adapter communicates over TCP on port 80. The `screenlogicpy` library (used by the core integration) implements most protocol commands but does not include `SetPumpSpeed`. This integration sends the raw command through the library's `async_send_message` API on the existing gateway connection.

The pump status query (message 12584) returns presets with `device_id` fields that map to circuit IDs. These circuit IDs use a +499 offset to map to the named circuits in the gateway data (e.g., device_id 5 = circuit 504 = "Waterfall 1").

## Entities

Each pump preset creates a `number` entity:

| Entity | Description |
|--------|-------------|
| `number.pump_N_circuit_M_rpm` | RPM slider for pump N, circuit M |
| `number.pump_N_circuit_M_gpm` | GPM slider (for GPM-mode presets) |

The friendly name uses the resolved circuit name, e.g., "Pool Pump RPM" or "Waterfall 1 Pump RPM".

## Tested with

- Pentair IntelliTouch i10+3D controller
- Pentair ScreenLogic adapter (firmware 5.2 Build 738.0)
- Pentair IntelliFlo VS pumps
- Home Assistant 2025.5

## License

MIT
