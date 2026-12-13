# ESPHome P1 reader for ORES smart meters (Wallonia, Belgium)

An ESP32 plugged into the P1 port of the digital electricity meter, sending the readings to Home Assistant every 15 seconds (the meter itself sends one every second; `request_interval` in the YAML sets the pace): import and export for peak and off-peak tariffs, live power, voltage, current and the active tariff.

Tested on an ORES Landis+Gyr meter (P1 version `50221`), with a Wemos D1 Mini ESP32 powered by the P1 port itself.

## Hardware

- A **Wemos D1 Mini ESP32** (any ESP32 works if you adapt the RX pin).
- A **6-wire RJ12 cable** (6P6C): one plug goes into the meter, the other end is cut and soldered to the board.
- A **4.7 kΩ resistor**.
- The **P1 port enabled** by ORES: it is off by default and you have to ask ORES to enable it.

## Wiring

![What to solder where](docs/wiring.png)

The path of each wire, from the RJ12 plug to the board's pads:

![Wire routing](docs/wiring-routing.png)

Both diagrams are also available as SVG in `docs/`.

| Wire | P1 pin | Function | On the board |
|---|---|---|---|
| White | 1 | +5 V | joined to black, and to **VCC** to power the board from the meter |
| Black | 2 | Data Request | joined to white (the meter then sends data continuously) |
| Red | 3 | Data ground | **GND** |
| Green | 4 | Not used | cut and insulated |
| Yellow | 5 | Data | **IO16** |
| Blue | 6 | Power ground | **GND** |

Add a **4.7 kΩ resistor between IO16 and 3.3V**. The meter's data line is open collector, and the ESP32's internal pull-up is too weak for the telegrams to come through cleanly.

Before soldering, check the cable's orientation: with the plug in the enabled P1 port, put the multimeter's + on white and − on blue, you should read +5 V. If you read −5 V, the colour order is reversed.

Be careful:

- Never connect the data line to 5 V: the ESP32's inputs are not 5 V tolerant.
- Once white is on VCC, never plug in USB while the board is on the meter. Updates go over Wi-Fi.
- The P1 port supplies about 250 mA. If the board keeps rebooting, add a 470 to 1000 µF capacitor between VCC and GND. The configuration already lowers the Wi-Fi transmit power.

## Installation

1. Copy `secrets.example.yaml` to `secrets.yaml` and fill in your own values (Wi-Fi, API key, passwords).
2. Build and flash over USB the first time, with the board unplugged from the meter:
   ```
   esphome run compteur-p1.yaml
   ```
3. Afterwards, over Wi-Fi: `esphome run compteur-p1.yaml --device <board IP address>`.
4. In Home Assistant, add the ESPHome device with the API key from your `secrets.yaml`.

Use an ESPHome version close to your Home Assistant version. Firmware built with a much newer ESPHome than Home Assistant can make only some of the sensors show up.

On Windows, build from PowerShell rather than Git Bash: the ESP-IDF installer refuses MSys/Mingw environments.

## In Home Assistant

- In Belgium, **tariff 1 is peak** (heures pleines) and **tariff 2 is off-peak** (heures creuses).
- Energy dashboard: the two "Prélevé" sensors as grid consumption, the two "Injecté" sensors as return to grid, "Puissance prélevée" as grid power.
- Since 2026, Wallonia's dual-rate off-peak hours are 11:00 to 17:00 and 22:00 to 07:00, every day.

The sensor names in `compteur-p1.yaml` are in French; rename them as you like.

## Troubleshooting

- **Nothing in the logs**: the P1 port is not enabled (0 V between white and blue), or the data line is on the wrong pin.
- **The start of each telegram arrives but nothing is decoded**: check the 4.7 kΩ resistor between IO16 and 3.3V, then try `rx_buffer_size` and `max_telegram_length` at 4096.

## License

MIT
