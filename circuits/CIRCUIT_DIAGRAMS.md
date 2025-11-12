# Circuit Diagrams and Electrical Specifications
## 3-Feet Humanoid Robot

---

## 1. POWER DISTRIBUTION CIRCUIT

### Main Power System
```
[22.2V LiPo Battery 6S 10000mAh]
    |
    +--[Fuse 30A]--[Main Switch]--[Voltage Monitor]
                          |
                          +--[DC-DC 22V→12V 10A]--→ Servo Power Bus
                          |
                          +--[DC-DC 22V→5V 5A]----→ Raspberry Pi, Arduino
                          |
                          +--[DC-DC 22V→3.3V 2A]--→ Sensors (IMU, etc.)
```

### Components Required:
- **Main Battery**: 6S LiPo (22.2V, 10000mAh) - ₹3,500
- **BMS (Battery Management System)**: 6S 20A - ₹500
- **DC-DC Converter (12V)**: LM2596 Step-down module - ₹200
- **DC-DC Converter (5V)**: UBEC 5V 5A - ₹300
- **DC-DC Converter (3.3V)**: AMS1117-3.3V - ₹50
- **30A Fuse**: Automotive blade fuse - ₹30
- **Main Switch**: 30A toggle switch - ₹150
- **Voltage Monitor**: LED voltmeter - ₹100

### Power Bus Distribution:
```
[12V Bus] ----------------+--→ All Servos (28+ servos)
                          |
                          +--→ Emergency systems

[5V Bus] -----------------+--→ Raspberry Pi 4
                          |
                          +--→ Arduino Mega
                          |
                          +--→ USB Hub
                          |
                          +--→ Camera

[3.3V Bus] ---------------+--→ IMU (MPU9250)
                          +--→ Ultrasonic sensors
                          +--→ Other I2C devices
```

---

## 2. MICROCONTROLLER CONNECTIONS

### Raspberry Pi 4 Connections
```
GPIO Pins:
- GPIO 2 (SDA): I2C for IMU
- GPIO 3 (SCL): I2C for IMU
- GPIO 14 (TXD): Serial to Arduino
- GPIO 15 (RXD): Serial from Arduino
- GPIO 17: Emergency stop monitor
- GPIO 22-29: Ultrasonic sensors (Trig/Echo)

USB Ports:
- USB 1: Camera
- USB 2: WiFi Adapter (if needed)
- USB 3: Arduino Mega

Power:
- 5V via GPIO or USB-C
- Current: 3A
```

### Arduino Mega 2560 Connections
```
Digital Pins:
- D2: Emergency stop button (interrupt)
- D3-D13: Servo control (PWM)
- D22-D53: Additional servo control

Analog Pins:
- A0-A7: Force sensors (FSR)
- A8-A10: Current sensors
- A11-A13: Temperature sensors

Serial:
- Serial0 (TX0/RX0): USB to Raspberry Pi
- Serial1 (TX1/RX1): Optional Bluetooth

I2C:
- SDA/SCL: PCA9685 PWM driver(s)

Power:
- 5V via USB or Vin
- Current: 500mA
```

---

## 3. SENSOR WIRING

### IMU (MPU9250) Wiring
```
MPU9250           Raspberry Pi
--------          ------------
VCC    ------→    3.3V
GND    ------→    GND
SDA    ------→    GPIO 2 (SDA)
SCL    ------→    GPIO 3 (SCL)
INT    ------→    GPIO 4 (optional)
```

### Force Sensor Resistors (FSR) - Per Foot
```
For each FSR (8 total):

FSR ----+---- 10kΩ to GND
        |
        +---- to Arduino Analog Pin

Voltage divider provides 0-5V signal
```

### Ultrasonic Sensors (HC-SR04)
```
HC-SR04           Raspberry Pi
--------          ------------
VCC    ------→    5V
GND    ------→    GND
Trig   ------→    GPIO (via 1kΩ resistor)
Echo   ------→    GPIO (via voltage divider 2kΩ/1kΩ)

Note: Echo is 5V, need voltage divider for 3.3V GPIO!
```

---

## 4. SERVO CONTROL CIRCUIT

### Using PCA9685 PWM Driver
```
PCA9685 (16 channels)      Arduino Mega
---------------------      ------------
VCC    ------------→       5V
GND    ------------→       GND
SDA    ------------→       SDA (Pin 20)
SCL    ------------→       SCL (Pin 21)
OE     ------------→       GND (always enabled)

V+     ------------→       12V Servo Bus
GND    ------------→       GND (common ground)

Servo Channels 0-15:
  Signal → To servo signal wire
  V+     → Shared 12V bus
  GND    → Shared ground
```

**Note**: For 28 servos, use 2x PCA9685 boards
- Board 1: Address 0x40 (channels 0-15)
- Board 2: Address 0x41 (channels 16-31)

### Servo Power Filtering
```
12V Servo Bus:
[12V DC-DC] --→ [1000μF Capacitor] --→ [Servos]
                        ↓
                      [GND]

Add 100μF capacitor near each servo for noise reduction
```

---

## 5. SAFETY CIRCUITS

### Emergency Stop Circuit
```
[E-Stop Button] --→ [Pull-up 10kΩ to 3.3V]
                            |
                            +--→ Arduino D2 (Interrupt)
                            |
                            +--→ Raspberry Pi GPIO 17
                            |
                            ↓
                          [GND]

When pressed: Signal goes LOW
Triggers interrupt on both controllers
```

### Current Sensing Circuit (ACS712)
```
ACS712-20A          Arduino
----------          -------
VCC   ------→       5V
GND   ------→       GND
OUT   ------→       A8/A9/A10

Sensitivity: 100mV/A
0A = 2.5V, 20A = 4.5V
```

### Voltage Monitor with Alarm
```
[Battery +] --→ [Voltage Divider 10kΩ/2.2kΩ]
                         |
                         +--→ Arduino A14
                         |
                      [Buzzer] ←-- Arduino D50 (via transistor)
```

---

## 6. COMMUNICATION CIRCUITS

### WiFi Module (ESP8266)
```
ESP8266           Raspberry Pi
-------           ------------
VCC   ------→     3.3V
GND   ------→     GND
TX    ------→     RXD (GPIO 15)
RX    ------→     TXD (GPIO 14)
CH_PD ------→     3.3V
GPIO0 ------→     (boot mode)
```

### Bluetooth Module (HC-05)
```
HC-05             Arduino
-----             -------
VCC   ------→     5V
GND   ------→     GND
TXD   ------→     RX1 (Pin 19)
RXD   ------→     TX1 (Pin 18) via voltage divider
```

---

## 7. PCB LAYOUT RECOMMENDATIONS

### Main Power Distribution Board
- Size: 10cm x 15cm
- 2-layer PCB
- Thick traces for power (2mm for 12V bus)
- Large ground plane
- Screw terminals for battery input
- XT60 connectors for high current

### Sensor Breakout Board
- Size: 5cm x 7cm
- Centralized I2C bus
- Pull-up resistors (4.7kΩ) on SDA/SCL
- Filtering capacitors (100nF) on each sensor VCC
- Status LEDs for power

---

## 8. CABLE SPECIFICATIONS

### Power Cables
- **Battery to Main Board**: 14 AWG silicone wire
- **12V Servo Bus**: 16 AWG silicone wire
- **5V/3.3V**: 22 AWG wire

### Signal Cables
- **Servo Signals**: 24 AWG, twisted pairs
- **I2C**: 26 AWG, twisted pairs with ground
- **USB**: Shielded USB cables

### Cable Management
- Use spiral cable wrap
- Color coding:
  - Red: Power positive
  - Black: Ground
  - Yellow: Servo signals
  - Blue: I2C/Serial
  - Green: Sensors

---

## 9. GROUNDING SCHEME

```
[Battery Ground] ←--- Common Ground Point
       |
       +--→ Power circuits ground
       +--→ Raspberry Pi ground
       +--→ Arduino ground
       +--→ Servo ground
       +--→ Sensor ground

Important: Single point ground to avoid ground loops!
```

---

## 10. BILL OF MATERIALS (ELECTRICAL)

| Component | Quantity | Price (₹) |
|-----------|----------|-----------|
| LiPo 6S 10000mAh | 1 | 3,500 |
| BMS 6S 20A | 1 | 500 |
| DC-DC 12V 10A | 1 | 200 |
| DC-DC 5V 5A | 1 | 300 |
| DC-DC 3.3V | 1 | 50 |
| PCA9685 (2x) | 2 | 400 |
| Arduino Mega | 1 | 1,500 |
| Raspberry Pi 4 4GB | 1 | 4,500 |
| MPU9250 IMU | 1 | 800 |
| HC-SR04 (4x) | 4 | 400 |
| FSR sensors (8x) | 8 | 800 |
| ACS712 (3x) | 3 | 300 |
| Wires, connectors | - | 1,000 |
| **TOTAL** | | **₹14,250** |

---

**Created for: 3-Feet Humanoid Robot Project**
**Make in India 🇮🇳**
