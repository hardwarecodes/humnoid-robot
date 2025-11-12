# 3-Feet Humanoid Robot Complete Build Guide
## Full Mobility | Research + Education + Defense Applications | ₹50,000 Budget

---

## 🤖 Robot Specifications

### Physical Dimensions
- **Height**: 3 feet (91.4 cm)
- **Arm Span**: 2.5 feet (76 cm)
- **Weight**: 8-10 kg (with batteries)
- **Chest Width**: 25 cm
- **Base/Foot Size**: 15x20 cm each

### Mobility Capabilities
- **Walking Speed**: 0.5-1 km/hr
- **Degrees of Freedom**: 25-30 DOF
- **Balance**: Dynamic balancing with IMU
- **Terrain**: Flat surfaces, small obstacles (2-3cm)
- **Operating Time**: 1-2 hours continuous

---

## 🦾 Complete Parts List with Sources

### 1. WALKING MECHANISM (Most Critical)

#### Hip Assembly (₹8,000)
```
Motors Required:
- Hip Yaw (rotation): 2x High torque servo (35kg-cm) = ₹2,000
- Hip Pitch (forward/back): 2x High torque servo (35kg-cm) = ₹2,000
- Hip Roll (side): 2x Medium torque servo (20kg-cm) = ₹1,600

Parts:
- Ball bearings (16mm): 6 pieces = ₹300
- Aluminum brackets (custom cut): ₹500
- Hip joint assembly frame: ₹300
- Timing belts (GT2): ₹200
- Steel rods (8mm): ₹200

Sources:
- Old treadmill: Hip motor assembly
- Car seat adjustment motors: High torque
- Washing machine: Main motor for torque
```

#### Knee Assembly (₹4,000)
```
Motors:
- Knee joint: 2x High torque servo (35kg-cm) = ₹2,000
- Support springs: Car suspension springs (small) = ₹400

Parts:
- Knee brackets (aluminum L-channel): ₹300
- Shock absorbers (RC car parts): ₹500
- Joint stabilizers: ₹300

Sources:
- Old gym equipment: Knee joint mechanisms
- Mountain bike: Rear suspension for shock absorption
```

#### Ankle & Foot Assembly (₹5,000)
```
Motors:
- Ankle pitch: 2x Servo (20kg-cm) = ₹1,600
- Ankle roll: 2x Servo (15kg-cm) = ₹1,200

Parts:
- Foot plates (aluminum/wood): ₹400
- Pressure sensors (FSR): 8 pieces = ₹800
- Rubber padding: ₹200
- Anti-slip material: ₹200

Critical for Balance:
- IMU sensor (MPU6050/9250): ₹500
- Load cells (under feet): ₹300

Sources:
- Old weighing scale: Load cells
- Smartphone: Gyroscope/accelerometer
- Sports shoes: Sole design reference
```

### 2. UPPER BODY ASSEMBLY (₹12,000)

#### Torso Frame (₹2,000)
```
Structure:
- Main spine: Aluminum extrusion (2040) = ₹800
- Chest plate: Acrylic/aluminum sheet = ₹400
- Back plate: PC cabinet side panel = Free
- Internal mounting: 3D printed/thermocol = ₹300

Rotation:
- Waist rotation motor: Stepper NEMA 23 = ₹500

Sources:
- Old PC cases: Frame structure
- Aluminum window frames: Main support
```

#### Arm Assembly (Each arm ₹3,500, Total ₹7,000)
```
Shoulder:
- Pitch: Servo 20kg-cm = ₹400
- Roll: Servo 15kg-cm = ₹350
- Yaw: Servo 10kg-cm = ₹300

Elbow:
- Single DOF: Servo 15kg-cm = ₹350

Wrist:
- Pitch: Servo 5kg-cm = ₹200
- Roll: Servo 5kg-cm = ₹200

Hand/Gripper:
- Finger servos: 3x micro servos = ₹450
- Gripper mechanism: ₹250

Structure:
- PVC pipes (1 inch): ₹100
- Joint brackets: ₹200
- Wiring conduit: ₹100

Sources:
- Robotic arm kits (old): Complete arm assembly
- Prosthetic limbs (damaged): Joint mechanisms
```

#### Head & Neck (₹3,000)
```
Motors:
- Neck pan: Servo 10kg-cm = ₹300
- Neck tilt: Servo 10kg-cm = ₹300
- Neck roll: Servo 5kg-cm = ₹200

Components:
- Camera: USB webcam or Pi camera = ₹500
- Ultrasonic sensors: 3 pieces = ₹300
- LED matrix display (eyes): ₹400
- Speaker: ₹200
- Microphone array: ₹300

Structure:
- Head shell: 3D printed/thermocol = ₹200
- Neck joint: Universal joint (car) = ₹300

Sources:
- Old CCTV camera: Pan-tilt mechanism
- Car rear-view mirror: Ball joint for neck
```

### 3. CONTROL SYSTEM (₹10,000)

#### Main Processing (₹5,000)
```
Option 1: Raspberry Pi Setup
- Raspberry Pi 4 (4GB): ₹4,500
- Cooling system: ₹300
- SD Card (64GB): ₹500

Option 2: Mini PC
- Old Intel NUC: ₹3,000
- RAM upgrade: ₹1,000
- SSD: ₹1,000

Option 3: Laptop Board
- Old laptop motherboard: Free from e-waste
- Power regulation: ₹500
```

#### Motor Controllers (₹3,500)
```
- Arduino Mega 2560: ₹1,500
- 32-channel Servo Controller: ₹800
- Motor drivers (L298N): 4 pieces = ₹600
- Emergency stop circuit: ₹200
- Voltage regulators: ₹400
```

#### Communication (₹1,500)
```
- WiFi module (ESP8266): ₹300
- Bluetooth module: ₹200
- RC receiver (for manual control): ₹500
- USB hub: ₹200
- Cables and connectors: ₹300
```

### 4. POWER SYSTEM (₹8,000)

#### Battery Pack (₹5,000)
```
Main Power:
- LiPo 6S 10000mAh (22.2V): ₹3,500
OR
- 18650 cells (30 pieces): ₹3,000
- BMS board: ₹500
- Battery case: ₹300

Backup:
- 12V 7Ah lead acid: ₹800
```

#### Power Distribution (₹3,000)
```
- DC-DC converters (24V to 12V, 5V, 3.3V): ₹800
- Power distribution board: ₹400
- Fuses and protection: ₹300
- Emergency cutoff switch: ₹200
- Voltage/current monitoring: ₹500
- Charging system: ₹800
```

### 5. SENSORS PACKAGE (₹5,000)

#### Navigation Sensors
```
- IMU (MPU9250): ₹800
- Ultrasonic (HC-SR04): 6 pieces = ₹600
- IR sensors: 8 pieces = ₹400
- Compass module: ₹300
```

#### Vision System
```
- Primary camera: USB/Pi camera = ₹1,500
- Depth sensor (optional): ₹1,000
- OpenCV compatible: Check specs
```

#### Feedback Sensors
```
- Current sensors: ₹400
- Temperature sensors: ₹200
- Encoders (from old printers): Free
- Limit switches: ₹300
```

### 6. SPECIAL FEATURES FOR APPLICATIONS

#### Research Features
```
- Data logging system: SD card module = ₹200
- Wireless data transmission: ₹300
- Multi-sensor fusion capability
- ROS compatible architecture
```

#### Education Features
```
- LED status indicators: ₹300
- LCD display for info: ₹500
- Easy-access programming ports
- Modular design for learning
```

#### Defense/Security Features
```
- Night vision (IR camera): ₹2,000
- Encrypted communication: Software
- Autonomous patrol mode
- Intrusion detection sensors: ₹500
- Smoke/gas sensors: ₹800
- GPS module: ₹1,000
```

---

## 🔧 Assembly Process (Step-by-Step)

### Phase 1: Lower Body (Week 1-2)

#### Day 1-3: Foot Assembly
```
1. Cut foot plates (15x20cm) from aluminum/wood
2. Install pressure sensors at 4 corners
3. Mount ankle servo brackets
4. Add rubber padding for grip
5. Install limit switches for safety
```

#### Day 4-6: Ankle to Knee
```
1. Connect ankle servos to foot plates
2. Build shin structure with PVC/aluminum
3. Install knee joint with high-torque servo
4. Add shock absorber parallel to knee
5. Route all wiring through shin
```

#### Day 7-10: Hip Assembly
```
1. Build hip frame with aluminum angles
2. Install 3 servos per leg (yaw, pitch, roll)
3. Connect thigh sections
4. Test range of motion
5. Add mechanical stops for safety
```

#### Day 11-14: Walking Tests
```
1. Connect to Arduino for basic control
2. Test weight distribution
3. Implement basic balance with IMU
4. Static standing position
5. Weight shifting tests
```

### Phase 2: Upper Body (Week 3-4)

#### Day 15-17: Torso Frame
```
1. Build spine with aluminum extrusion
2. Mount motor controllers inside
3. Add waist rotation mechanism
4. Install power distribution
5. Cable management system
```

#### Day 18-21: Arms Assembly
```
1. Build shoulder joints (3 DOF each)
2. Connect upper arm sections
3. Install elbow joints
4. Add forearm and wrist
5. Build gripper mechanism
```

#### Day 22-24: Head & Neck
```
1. Build neck mechanism (3 DOF)
2. Mount camera and sensors
3. Install speakers and mic
4. LED matrix for expressions
5. Complete head shell
```

### Phase 3: Integration (Week 5-6)

#### Day 25-28: Electronics Integration
```
1. Install main processor (Pi/laptop)
2. Connect all motor controllers
3. Wire all sensors
4. Power system installation
5. Emergency stop implementation
```

#### Day 29-35: Programming & Testing
```
1. Basic motor control
2. Sensor integration
3. Balance algorithms
4. Walking gait programming
5. Object detection
6. Speech system
7. Remote control
```

#### Day 36-42: Advanced Features
```
1. Autonomous navigation
2. Face recognition
3. Gesture recognition
4. Task automation
5. Safety protocols
6. Performance optimization
```

---

## ⚙️ Critical Technical Details

### Walking Algorithm Requirements
```
Balance Control:
- IMU feedback at 100Hz minimum
- PID control for stability
- Center of mass calculation
- Zero Moment Point (ZMP) control

Gait Pattern:
- Static walk (always 3 points contact)
- Step height: 2-3cm
- Step length: 10-15cm
- Lateral sway compensation
```

### Power Calculations
```
Standing: 20-30W
Walking: 60-80W
Arm movement: 10-15W per arm
Peak load: 120W
Battery life: 1-2 hours

Servo current draw:
- Large servo (35kg): 2-3A peak
- Medium servo (20kg): 1.5A peak
- Small servo (10kg): 1A peak
```

### Weight Distribution
```
Feet & ankles: 1.5kg
Legs & knees: 2kg
Hips & waist: 1.5kg
Torso & arms: 2kg
Head & neck: 0.5kg
Electronics: 1kg
Battery: 1.5kg
Total: ~10kg
```

### Structural Strength Requirements
```
Leg servos: Must handle 10kg static
Knee joint: 15kg load capacity
Hip joint: 20kg load capacity
Ankle: 10kg + dynamic forces
Materials: 6061 Aluminum preferred
```

---

## 🛡️ Safety Systems (CRITICAL)

### Mechanical Safety
```
1. Emergency stop button (hardware cutoff)
2. Servo temperature monitoring
3. Current limiting on all motors
4. Mechanical stops on all joints
5. Soft starts for all movements
6. Fall detection and protection
```

### Software Safety
```
1. Watchdog timers
2. Sensor sanity checks
3. Movement speed limits
4. Collision detection
5. Auto-shutdown on errors
6. Safe mode operation
```

### Operational Safety
```
1. Keep-out zones programming
2. Human detection priority
3. Soft materials on contact points
4. Audio warnings for movement
5. Status LED indicators
```

---

## 📊 Performance Specifications

### Research Capabilities
- Data collection: 100Hz sensor sampling
- Connectivity: WiFi, Bluetooth, USB
- Processing: Edge AI capable
- Experiments: Gait analysis, balance studies
- Modification: Modular design

### Education Features
- Programming: Python, C++, Block coding
- Curriculum: 50+ experiments possible
- Safety: Student-safe operation modes
- Visualization: Real-time data display
- Documentation: Complete learning materials

### Defense Applications
- Surveillance: 360° vision capable
- Patrol: 1-2 hour autonomous operation
- Detection: Motion, sound, heat sensors
- Communication: Encrypted data links
- Durability: Shock resistant design

---

## 💰 Budget Optimization Tips

### Where to Save Money
```
1. Use old laptop instead of new Pi: Save ₹4,000
2. Salvage motors from appliances: Save ₹5,000
3. 3D print from local maker space: Save ₹2,000
4. Group buying components: Save 20-30%
5. Use PVC instead of aluminum: Save ₹2,000
```

### Where NOT to Compromise
```
1. Leg servos (need high torque)
2. IMU sensor (critical for balance)
3. Power system (safety critical)
4. Emergency stop (mandatory)
5. Main processor (need processing power)
```

### Phased Buying Strategy
```
Month 1: Legs and basic control (₹20,000)
Month 2: Upper body and arms (₹15,000)
Month 3: Advanced sensors and features (₹10,000)
Month 4: Improvements and spares (₹5,000)
```

---

## 🚀 Getting Started Checklist

### Week 1 Shopping List
- [ ] 6x High torque servos (35kg-cm)
- [ ] Arduino Mega 2560
- [ ] IMU sensor (MPU9250)
- [ ] Aluminum angles and sheets
- [ ] Basic tools (if not available)
- [ ] Power supply for testing

### Essential Tools
- [ ] Screwdriver set
- [ ] Allen key set
- [ ] Wire strippers
- [ ] Soldering iron
- [ ] Multimeter
- [ ] Hot glue gun
- [ ] Drill machine
- [ ] Saw for cutting

### First Milestone
Build and test one complete leg with:
- Full 6 DOF movement
- Balance sensing
- Basic walking motion
- Weight support test

---

## 📚 Learning Resources

### YouTube Channels for Reference
1. **James Bruton** - Advanced humanoid builds
2. **InMoov Robot** - Open source humanoid
3. **Misty Robotics** - Professional examples
4. **Boston Dynamics** - Study their walking

### Important Documents
1. Zero Moment Point (ZMP) walking papers
2. PID control for robotics
3. Inverse kinematics for humanoids
4. ROS tutorials for robotics

### Indian Robotics Communities
1. Robotics India Forum
2. IIT/NIT Robotics Clubs
3. Maker's Asylum (Mumbai, Delhi, Bangalore)
4. Local Arduino/Raspberry Pi groups

---

## 🏁 Final Notes

### Critical Success Factors
1. **Start with static balance** before attempting walking
2. **Test each subsystem** thoroughly before integration
3. **Document everything** - wiring, code, problems
4. **Safety first** - always have emergency stop ready
5. **Iterative improvement** - Don't aim for perfection initially

### Common Pitfalls to Avoid
1. Underestimating power requirements
2. Poor wire management (causes failures)
3. Skipping mechanical stops (dangerous)
4. Not enough torque in leg motors
5. Ignoring heat dissipation

### Expected Timeline
- **Month 1-2**: Basic walking achieved
- **Month 3-4**: Arm integration and control
- **Month 5-6**: Advanced features and AI
- **Month 7+**: Application-specific customization

---

Remember: Shalu robot was built with patience and iteration. Start simple, test thoroughly, improve continuously!

*Jai Hind! Make in India! 🇮🇳*
