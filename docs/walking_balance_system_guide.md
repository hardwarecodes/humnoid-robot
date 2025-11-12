# Walking Mechanism & Balance System
## Critical Guide for 3-Feet Humanoid Robot

---

## 🚶 Walking Mechanics Explained

### Why Walking is Difficult
```
Challenges:
1. Center of gravity constantly shifting
2. Dynamic balance needed
3. High torque requirements
4. Precise timing coordination
5. Surface adaptation needed
6. Power consumption high
```

### Types of Walking Gaits

#### Static Walking (Recommended for Start)
```
Characteristics:
- Always 3+ contact points
- Slow but stable
- Center of mass always inside support polygon
- Speed: 0.1-0.3 km/hr
- Power: 40-50W

Step Sequence:
1. Shift weight to right foot
2. Lift left foot (2-3cm)
3. Move left foot forward (10cm)
4. Place left foot down
5. Shift weight to center
6. Repeat for right foot
```

#### Dynamic Walking (Advanced)
```
Characteristics:
- Controlled falling forward
- Higher speed (0.5-1 km/hr)
- Requires precise timing
- Power: 60-80W
- Need good sensors and control
```

---

## ⚖️ Balance System Design

### Critical Sensors for Balance

#### 1. IMU (Inertial Measurement Unit)
```
Model Options:
- MPU6050: Basic, 6-axis, ₹400
- MPU9250: 9-axis with magnetometer, ₹800
- BNO055: Pre-calibrated, easy, ₹2000

Placement:
- Primary: Hip center (most stable)
- Secondary: Chest (backup)
- Optional: Each foot (advanced)

Data Required:
- Roll, Pitch, Yaw angles
- Angular velocity (gyro)
- Linear acceleration
- Update rate: 100Hz minimum
```

#### 2. Force Sensors (FSR)
```
Placement (Each foot):
- Toe: 2 sensors
- Heel: 2 sensors
- Total: 8 sensors

Purpose:
- Detect ground contact
- Measure weight distribution
- Calculate ZMP (Zero Moment Point)
- Detect slipping

Specifications:
- Range: 0-10kg per sensor
- Response time: <5ms
- Cost: ₹100 per sensor
```

#### 3. Current Sensors
```
Purpose:
- Detect motor strain
- Prevent overload
- Measure actual torque

Placement:
- Each leg motor
- Monitor peak currents
- Auto-cutoff at limits
```

### Balance Control Algorithm

#### PID Control Basics
```
Components:
P (Proportional): Immediate response
I (Integral): Remove steady error
D (Derivative): Predict future error

Tuning Starting Values:
- P: 0.5-2.0
- I: 0.1-0.5
- D: 0.05-0.2

Adjust based on:
- Oscillation: Reduce P
- Slow response: Increase P
- Overshoot: Increase D
- Drift: Increase I
```

#### Zero Moment Point (ZMP)
```
Concept:
- Point where moment = 0
- Must stay inside support polygon
- Calculate from force sensors

Formula (simplified):
ZMP_x = Σ(Fi × Xi) / Σ(Fi)
ZMP_y = Σ(Fi × Yi) / Σ(Fi)

Where:
Fi = Force at sensor i
Xi, Yi = Position of sensor i
```

---

## 🦿 Detailed Leg Mechanism

### Hip Joint Design (Most Critical)

#### 3-DOF Hip Configuration
```
Yaw (Rotation):
- Motor: 35kg-cm servo
- Range: ±45 degrees
- Mount: Vertical axis
- Bearing: 20mm ball bearing

Pitch (Forward/Back):
- Motor: 35kg-cm servo
- Range: -30 to +90 degrees
- Mount: Horizontal axis
- Critical for walking

Roll (Side to side):
- Motor: 20kg-cm servo
- Range: ±20 degrees
- Mount: Horizontal perpendicular
- For balance adjustment
```

#### Mechanical Design
```
Materials:
- Main bracket: 5mm aluminum
- Servo horns: Aluminum upgrade
- Bearings: Steel ball bearings
- Fasteners: M4 bolts

Assembly:
1. Yaw servo at top (pelvis mount)
2. Pitch servo connected to yaw output
3. Roll servo connected to pitch output
4. Thigh attachment to roll output
```

### Knee Joint Design

#### Single DOF Knee
```
Motor: 35kg-cm servo
Range: 0 to 150 degrees
Gear ratio: 1:1.5 (optional)
Support: Parallel linkage

Parallel Spring System:
- Reduces load on servo
- Stores energy during bend
- Releases during extension
- Spring rate: 10N/cm
```

#### Knee Brackets
```
Material: 3mm aluminum L-channel
Width: 50mm
Connection: 4 bolts to servo
Support bearings: 12mm on sides
Cable management: Through center
```

### Ankle Joint Design

#### 2-DOF Ankle
```
Pitch (Up/Down):
- Motor: 20kg-cm servo
- Range: ±30 degrees
- Critical for walking

Roll (Side tilt):
- Motor: 15kg-cm servo
- Range: ±15 degrees
- For uneven surfaces
```

#### Foot Design
```
Dimensions:
- Length: 20cm
- Width: 15cm
- Toe overhang: 5cm
- Heel extension: 5cm

Materials:
- Base: 5mm aluminum/plywood
- Top: 3mm aluminum
- Bottom: Rubber sheet (5mm)

Features:
- 4 force sensors
- Adjustable toe spring
- Anti-slip pattern
```

---

## 🎯 Motor Selection Guide

### Torque Requirements Calculation

#### Static Torque
```
Formula: T = m × g × L

Where:
m = Mass above joint (kg)
g = 9.8 m/s²
L = Distance to center of mass (m)

Example (Knee):
m = 5kg (upper body + thigh)
L = 0.15m (15cm)
T = 5 × 9.8 × 0.15 = 7.35 Nm
   = 75 kg-cm

Safety factor: 2x
Required: 150 kg-cm
```

#### Dynamic Torque
```
Additional factors:
- Acceleration forces
- Impact forces
- Safety margin

Dynamic = Static × 2.5
```

### Servo Selection Chart

| Joint | Static Load | Dynamic Need | Recommended | Model Examples |
|-------|------------|--------------|-------------|----------------|
| Hip Pitch | 15kg-cm | 35kg-cm | 35-40kg-cm | DS3235, RDS3235 |
| Hip Roll | 10kg-cm | 25kg-cm | 25-30kg-cm | MG996R upgraded |
| Hip Yaw | 8kg-cm | 20kg-cm | 20-25kg-cm | DS3225 |
| Knee | 20kg-cm | 50kg-cm | 35-40kg-cm | DS3235 |
| Ankle Pitch | 10kg-cm | 25kg-cm | 20-25kg-cm | DS3220 |
| Ankle Roll | 5kg-cm | 12kg-cm | 15-20kg-cm | MG996R |

### Power Specifications

```
Voltage: 6-7.4V recommended
Current per servo:
- Idle: 100-200mA
- Moving: 500mA-1A
- Stall: 2-3A

Total system:
- Standing: 2-3A
- Walking: 8-12A
- Peak: 20A
```

---

## 🔄 Walking Implementation Steps

### Phase 1: Static Balance (Week 1)
```
Goals:
1. Stand on both feet
2. Maintain upright position
3. Respond to small pushes

Tests:
- Weight on both feet equal
- IMU shows <2° deviation
- Stays balanced for 5 minutes
```

### Phase 2: Weight Shifting (Week 2)
```
Goals:
1. Shift weight left/right
2. Maintain balance on one foot
3. Return to center

Tests:
- Lift one foot 1cm for 5 seconds
- Shift 80% weight to one side
- Smooth transitions
```

### Phase 3: First Steps (Week 3-4)
```
Goals:
1. Take single step forward
2. Maintain balance throughout
3. Stop safely

Sequence:
1. Shift weight right
2. Lift left foot 2cm
3. Move left forward 10cm
4. Place down gently
5. Shift weight center
6. Stop and balance
```

### Phase 4: Continuous Walking (Week 5-6)
```
Goals:
1. Chain multiple steps
2. Turn while walking
3. Stop on command

Parameters to tune:
- Step height: 2-5cm
- Step length: 10-15cm
- Step duration: 2-3 seconds
- Lateral sway: 3-5cm
```

---

## 🛠️ Mechanical Assembly Tips

### Joint Assembly Order
```
1. Start from feet up
2. Test each joint individually
3. Check range of motion
4. Verify servo centering
5. Mark zero positions
6. Add mechanical stops
```

### Cable Management
```
Rules:
1. Never tight cables at joints
2. Leave 20% extra length
3. Use spiral wrap
4. Separate power and signal
5. Secure every 10cm
```

### Common Mechanical Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| Servo jitter | Poor power | Add capacitors |
| Joint loose | Wear | Replace servo horn |
| Uneven gait | Calibration | Adjust zero points |
| Falls forward | COG too front | Add rear weight |
| Knee buckles | Weak servo | Add spring support |
| Foot slips | Poor grip | Better rubber pad |

---

## 📊 Testing Protocols

### Balance Testing
```
Test 1: Static Stand
- Duration: 5 minutes
- Max deviation: 2 degrees
- Power consumption: <3A

Test 2: Push Recovery
- Push force: 50-100g
- Recovery time: <2 seconds
- Max sway: 5cm

Test 3: Weight Shift
- Shift to one foot
- Hold for 10 seconds
- Return to center
```

### Walking Tests
```
Test 1: Single Step
- Step height: 3cm
- Step length: 10cm
- Success rate: 90%

Test 2: Straight Line
- Distance: 1 meter
- Deviation: <10cm
- Time: 60 seconds

Test 3: Turning
- 90 degree turn
- Radius: 50cm
- Success rate: 80%
```

### Endurance Testing
```
Test 1: Standing
- Duration: 30 minutes
- Temperature rise: <20°C
- Battery drain: <20%

Test 2: Walking
- Duration: 10 minutes
- Distance: 10 meters
- Battery drain: <40%
```

---

## 🚨 Safety Protocols

### Mechanical Safety
```
1. Servo temperature monitoring
   - Shutdown at 70°C
   - Warning at 60°C

2. Current limiting
   - Per servo: 3A max
   - Total: 20A max

3. Mechanical stops
   - Prevent over-rotation
   - Soft foam buffers

4. Emergency stop
   - Hardware button
   - Software command
   - Auto-stop on fall
```

### Testing Safety
```
1. Always test with support rope
2. Use foam padding around robot
3. Clear 2m radius area
4. Keep emergency stop ready
5. Start with low power tests
6. Monitor all temperatures
```

---

## 💡 Pro Tips from Experience

### What Works
```
1. Bigger feet = better stability
2. Lower COG = easier balance
3. Slower movements = more stable
4. Spring assistance = longer battery
5. Good wire management = fewer failures
```

### What Doesn't Work
```
1. Cheap servos in legs (will fail)
2. Rigid feet (need some flex)
3. Too fast movements (falls)
4. Ignoring temperature (burns servos)
5. Poor connections (intermittent failures)
```

### Debugging Guide

| Symptom | Likely Cause | Check First |
|---------|--------------|-------------|
| Falls backward | COG too far back | Add front weight |
| Falls forward | COG too far front | Check knee angle |
| Shakes/vibrates | PID gains too high | Reduce P gain |
| Slow response | PID gains too low | Increase P gain |
| Drifts to side | IMU calibration | Recalibrate IMU |
| Servo noise | Power issues | Check voltage |
| Random falls | Sensor noise | Add filtering |

---

## 📈 Performance Optimization

### Power Optimization
```
1. Use springs for energy storage
2. Optimize gait for efficiency
3. Reduce unnecessary movements
4. Use sleep modes when idle
5. Regenerative braking (advanced)
```

### Speed Optimization
```
1. Reduce step cycle time
2. Increase step length
3. Optimize trajectory
4. Parallel processing
5. Hardware acceleration
```

### Stability Optimization
```
1. Widen stance slightly
2. Lower center of gravity
3. Increase foot size
4. Add gyroscopic stabilization
5. Predictive balance control
```

---

## 🎯 Milestones & Success Criteria

### Week 1-2: Foundation
- ✅ Legs assembled
- ✅ Motors responding
- ✅ Can stand unsupported

### Week 3-4: Balance
- ✅ Weight shifting works
- ✅ IMU integrated
- ✅ Can lift one foot

### Week 5-6: First Steps
- ✅ Takes single step
- ✅ Recovers balance
- ✅ Repeatable success

### Week 7-8: Walking
- ✅ Continuous walking
- ✅ Can turn
- ✅ Obstacle detection

### Week 9-10: Advanced
- ✅ Stairs (small)
- ✅ Uneven surface
- ✅ Carry small load

---

Remember: Walking is the hardest part! Be patient, test thoroughly, and celebrate small victories!

*"Perseverance is the mother of success!" - Keep going! 💪*
