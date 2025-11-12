# 3D CAD Design Specifications
## 3-Feet Humanoid Robot - Mechanical Design

---

## SOFTWARE RECOMMENDATIONS

**Recommended CAD Software:**
1. **FreeCAD** (Free, open-source) - Best for beginners
2. **Fusion 360** (Free for students/hobbyists)
3. **SolidWorks** (Professional, if available)
4. **OnShape** (Free online CAD)

**File Formats to Use:**
- `.step` or `.stp` - For sharing and manufacturing
- `.stl` - For 3D printing
- `.dxf` - For laser cutting

---

## 1. FOOT ASSEMBLY

### Foot Plate Design
```
Dimensions: 200mm x 150mm x 5mm
Material: 5mm Aluminum sheet or plywood

Key Features:
- 4 mounting holes for FSR sensors (M3)
  Positions:
  * Front-left: (67, 37.5) from center
  * Front-right: (67, -37.5)
  * Rear-left: (-67, 37.5)
  * Rear-right: (-67, -37.5)

- 2 mounting holes for ankle servo bracket (M4)
  Centered at (0, 0), spaced 30mm apart

- Rubber pad mounting: Use industrial adhesive
- Edge radius: 5mm for safety

Bottom Surface:
- Apply 5mm rubber sheet (anti-slip)
- Pattern: Cross-hatch grooves 10mm apart

CAD Filename: foot_plate.step
```

### Ankle Bracket Design
```
Material: 3mm Aluminum L-bracket
Dimensions: 50mm x 50mm x 3mm

Features:
- Servo horn mounting: Standard servo horn pattern
- Ball bearing housing: 16mm diameter
- Rotation range: ±30° pitch, ±15° roll

CAD Filename: ankle_bracket.step
```

---

## 2. LEG ASSEMBLY

### Shin Structure
```
Length: 200mm
Material: 25mm x 25mm aluminum square tube OR PVC pipe

Features:
- Internal cable routing: 10mm diameter channel
- Servo mounting plates at both ends
- Weight: Minimize with hollow design

Mounting Points:
- Top: Knee joint (2x M4 bolts)
- Bottom: Ankle joint (2x M4 bolts)

CAD Filename: shin_structure.step
```

### Thigh Structure
```
Length: 200mm
Material: 25mm x 25mm aluminum square tube

Features:
- Reinforced servo mounting area
- Cable entry/exit points
- Mounting tabs for hip servos

CAD Filename: thigh_structure.step
```

### Knee Joint Assembly
```
Components:
1. Servo mounting bracket (5mm aluminum)
2. Support bearing housing (20mm diameter)
3. Shock absorber mount (RC car suspension)

Key Specifications:
- Rotation range: 0° to 150°
- Load capacity: 15kg minimum
- Mechanical stops at 0° and 150°

CAD Files:
- knee_bracket_upper.step
- knee_bracket_lower.step
- knee_assembly.step
```

---

## 3. HIP ASSEMBLY

### Hip Frame
```
Material: 5mm aluminum plate
Overall size: 150mm x 100mm x 80mm

3-DOF Configuration:
1. Yaw axis (vertical)
   - Servo: Base mounted
   - Bearing: 20mm ball bearing

2. Pitch axis (horizontal)
   - Servo: Mounted on yaw output
   - Bearing: 16mm ball bearing

3. Roll axis (horizontal perpendicular)
   - Servo: Mounted on pitch output
   - Output: Connection to thigh

Mounting:
- 4x M5 bolts to pelvis/waist
- Sealed ball bearings for smooth rotation
- Cable management channels

CAD Filename: hip_assembly_3dof.step
```

---

## 4. TORSO/CHASSIS

### Main Spine
```
Material: 2040 Aluminum extrusion
Length: 400mm

Features:
- T-slot mounting for components
- Internal wire routing
- Mounting points every 20mm

Components to Mount:
- Raspberry Pi (100mm from bottom)
- Arduino Mega (120mm from bottom)
- Battery pack (200mm from bottom, center of mass)
- Power distribution board (250mm)

CAD Filename: torso_spine.step
```

### Chest Plate
```
Material: 3mm acrylic or aluminum
Dimensions: 250mm x 200mm

Features:
- Ventilation holes (Ø10mm, 20mm grid)
- Shoulder servo mounting points
- Access panels for electronics
- Curved design for aesthetics (optional)

CAD Filename: chest_plate.step
```

### Pelvis/Waist Assembly
```
Material: 5mm aluminum plate
Dimensions: 180mm x 120mm

Features:
- Hip joint mounting (2x)
- Waist rotation servo mount (center)
- Bearing for waist rotation (25mm)
- Connection to spine (4x M5 bolts)

CAD Filename: pelvis_assembly.step
```

---

## 5. ARM ASSEMBLY

### Shoulder Joint (3-DOF)
```
Material: 3mm aluminum brackets

Configuration:
1. Pitch servo (up/down) - Mounted to chest
2. Roll servo (in/out) - On pitch output
3. Yaw servo (rotation) - On roll output

Dimensions: 60mm x 60mm mounting area
Weight target: <200g per arm

CAD Filename: shoulder_3dof.step
```

### Upper Arm
```
Length: 150mm
Material: PVC pipe (25mm diameter) or aluminum tube

Features:
- Elbow servo mounting at end
- Cable routing inside pipe
- Lightweight hollow design

CAD Filename: upper_arm.step
```

### Forearm and Wrist
```
Forearm Length: 150mm
Material: PVC pipe (20mm diameter)

Wrist:
- 2-DOF (pitch and roll)
- Compact servo mounting
- Gripper attachment point

CAD Filename: forearm_wrist.step
```

### Gripper/Hand
```
Type: 3-finger gripper
Material: 3D printed PLA or ABS

Features:
- 3x micro servos for finger control
- Grip width: 0-100mm
- Force: Gentle (adjustable)
- Mounting: Standard servo horn interface

CAD Filename: gripper_3finger.stl
```

---

## 6. HEAD AND NECK

### Neck Joint (3-DOF)
```
Material: Aluminum brackets

Pan (Yaw): ±90°
Tilt (Pitch): ±45°
Roll: ±30°

Compact design: 80mm x 60mm x 60mm

CAD Filename: neck_3dof.step
```

### Head Shell
```
Dimensions: 150mm x 120mm x 150mm
Material: 3D printed ABS or thermoformed plastic

Features:
- Camera mounting (front center)
- Ultrasonic sensor mounts (3x: front, left, right)
- LED matrix eyes (optional)
- Speaker grille
- Microphone holes (2x for stereo)
- Access hatch for electronics

Style: Humanoid or custom design

CAD Filename: head_shell.stl
```

---

## 7. MOUNTING BRACKETS AND HARDWARE

### Standard Servo Bracket
```
Material: 2mm aluminum
Dimensions: Servo-specific

Variants needed:
- For 35kg-cm servos (large)
- For 20kg-cm servos (medium)
- For 10kg-cm servos (small)

CAD Files:
- servo_bracket_large.step
- servo_bracket_medium.step
- servo_bracket_small.step
```

### Universal Joint Connectors
```
For connecting:
- Servo horns to structure
- Rotating joints

Material: Aluminum
Include: Bearing housings

CAD Filename: universal_connectors.step
```

---

## 8. ASSEMBLY TOLERANCES

**Critical Fits:**
- Bearing housings: H7 tolerance
- Servo mounting holes: +0.5mm clearance
- Joint pivots: 0.1mm backlash maximum

**Material Thickness:**
- Account for material actual thickness (e.g., "3mm" acrylic is often 2.8mm)

**Thread Inserts:**
- Use M3/M4 threaded inserts in plastic parts
- Drill & tap aluminum parts

---

## 9. WEIGHT DISTRIBUTION TARGET

```
Component          Weight (kg)    Position
---------          -----------    --------
Feet & ankles      1.5            Ground level
Legs (lower)       2.0            150mm height
Pelvis & hips      1.5            300mm height
Torso & battery    2.5            450mm height (COM here!)
Arms               1.0            500mm height
Head & neck        0.5            700mm height
---------          -----
TOTAL:             9.0 kg

Center of Mass Target: 450mm height, 0mm lateral offset
```

---

## 10. MANUFACTURING NOTES

### 3D Printing
- **Settings for structural parts:**
  - Infill: 40-60%
  - Wall thickness: 3-4 perimeters
  - Material: PETG or ABS (stronger than PLA)

### Laser Cutting
- **Aluminum sheets:**
  - 3mm for brackets
  - 5mm for load-bearing parts

### Machining
- Drill press for precise holes
- Tap for threads
- Deburr all edges

---

## 11. CAD CHECKLIST

Before finalizing each part:
- [ ] All dimensions verified against servo datasheets
- [ ] Mounting holes sized correctly
- [ ] Clearance for cables and wiring
- [ ] Assembly sequence verified (can it be assembled?)
- [ ] Weight minimized
- [ ] Mechanical stops designed in
- [ ] Bearing/bushing locations marked
- [ ] Export .step and .stl files

---

## 12. RECOMMENDED CAD WORKFLOW

**Phase 1: Create Individual Parts**
1. Foot plates
2. Ankle brackets
3. Shin/thigh tubes
4. Knee joints
5. Hip assembly
6. Pelvis
7. Torso spine
8. Chest plate
9. Arms (shoulder, elbow, wrist)
10. Gripper
11. Neck joints
12. Head shell

**Phase 2: Create Assemblies**
1. Complete leg assembly
2. Hip-to-leg assembly
3. Torso assembly
4. Arm assemblies
5. Head assembly

**Phase 3: Full Robot Assembly**
1. Combine all subassemblies
2. Check interference
3. Verify range of motion
4. Calculate actual COM
5. Add hardware (bolts, bearings)

**Phase 4: Documentation**
1. Exploded views
2. Assembly instructions
3. Bill of materials
4. Manufacturing drawings

---

**Tools to Generate:**
- Assembly animations (for build guide)
- Stress analysis (for load-bearing parts)
- Motion simulation (for gait testing)

**CAD Project File Structure:**
```
/cad
  /parts
    /legs
    /arms
    /torso
    /head
  /assemblies
    /leg_assembly
    /arm_assembly
    /full_robot
  /drawings
  /simulations
  /exports
    /step
    /stl
    /dxf
```

---

**Created for: 3-Feet Humanoid Robot Project**
**Make in India 🇮🇳**
