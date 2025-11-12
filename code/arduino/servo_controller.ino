/*
 * Arduino Servo Controller for Humanoid Robot
 * Receives commands from Raspberry Pi via Serial
 * Controls 32 servos using multiple servo controllers
 *
 * Commands:
 * - S,channel,angle : Set servo angle
 * - R,channel : Read servo angle
 * - C : Center all servos
 * - RELAX : Relax all servos
 * - STOP : Emergency stop
 * - A,sensor : Read analog sensor
 */

#include <Servo.h>

// Configuration
#define MAX_SERVOS 32
#define SERIAL_BAUD 115200
#define EMERGENCY_STOP_PIN 2
#define STATUS_LED_PIN 13

// Servo objects
Servo servos[MAX_SERVOS];
int servoAngles[MAX_SERVOS];
boolean servoAttached[MAX_SERVOS];

// Analog sensor pins for FSR (Force Sensitive Resistors)
const int FSR_PINS[] = {A0, A1, A2, A3, A4, A5, A6, A7};
const int NUM_FSR = 8;

// Current sensors
const int CURRENT_SENSOR_PINS[] = {A8, A9, A10};
const int NUM_CURRENT = 3;

// Temperature sensors
const int TEMP_SENSOR_PINS[] = {A11, A12, A13};
const int NUM_TEMP = 3;

// Emergency stop flag
volatile boolean emergencyStop = false;

// Command buffer
String commandBuffer = "";

void setup() {
  // Initialize serial communication
  Serial.begin(SERIAL_BAUD);

  // Initialize emergency stop pin
  pinMode(EMERGENCY_STOP_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(EMERGENCY_STOP_PIN), emergencyStopISR, FALLING);

  // Initialize status LED
  pinMode(STATUS_LED_PIN, OUTPUT);
  digitalWrite(STATUS_LED_PIN, LOW);

  // Initialize servo arrays
  for (int i = 0; i < MAX_SERVOS; i++) {
    servoAttached[i] = false;
    servoAngles[i] = 90; // Default center position
  }

  // Wait for serial connection
  delay(1000);

  Serial.println("Arduino Servo Controller Ready");
  Serial.println("Waiting for commands...");

  // Blink LED to indicate ready
  blinkLED(3);
}

void loop() {
  // Check for emergency stop
  if (emergencyStop) {
    handleEmergencyStop();
    return;
  }

  // Check for serial commands
  if (Serial.available() > 0) {
    char c = Serial.read();

    if (c == '\n') {
      // Process complete command
      processCommand(commandBuffer);
      commandBuffer = "";
    } else {
      commandBuffer += c;
    }
  }

  // Monitor current sensors for overload
  monitorCurrentSensors();

  // Monitor temperature sensors
  monitorTemperatureSensors();
}

void processCommand(String cmd) {
  cmd.trim();

  if (cmd.length() == 0) {
    return;
  }

  // Parse command
  if (cmd.startsWith("S,")) {
    // Set servo: S,channel,angle
    handleSetServo(cmd);
  }
  else if (cmd.startsWith("R,")) {
    // Read servo: R,channel
    handleReadServo(cmd);
  }
  else if (cmd.startsWith("A,")) {
    // Read analog sensor: A,sensor_type,pin
    handleReadAnalog(cmd);
  }
  else if (cmd == "C") {
    // Center all servos
    centerAllServos();
  }
  else if (cmd == "RELAX") {
    // Relax all servos
    relaxAllServos();
  }
  else if (cmd == "STOP") {
    // Emergency stop
    emergencyStop = true;
    Serial.println("EMERGENCY STOP ACTIVATED");
  }
  else if (cmd == "FSR") {
    // Read all FSR sensors
    readAllFSR();
  }
  else if (cmd == "CURRENT") {
    // Read all current sensors
    readAllCurrent();
  }
  else if (cmd == "TEMP") {
    // Read all temperature sensors
    readAllTemperature();
  }
  else if (cmd == "STATUS") {
    // Send status
    sendStatus();
  }
  else {
    Serial.print("Unknown command: ");
    Serial.println(cmd);
  }
}

void handleSetServo(String cmd) {
  // Parse: S,channel,angle
  int firstComma = cmd.indexOf(',');
  int secondComma = cmd.indexOf(',', firstComma + 1);

  if (firstComma == -1 || secondComma == -1) {
    Serial.println("Error: Invalid servo command");
    return;
  }

  int channel = cmd.substring(firstComma + 1, secondComma).toInt();
  int angle = cmd.substring(secondComma + 1).toInt();

  // Validate
  if (channel < 0 || channel >= MAX_SERVOS) {
    Serial.print("Error: Invalid channel ");
    Serial.println(channel);
    return;
  }

  if (angle < 0 || angle > 180) {
    Serial.print("Error: Invalid angle ");
    Serial.println(angle);
    return;
  }

  // Attach servo if not already attached
  if (!servoAttached[channel]) {
    int pin = channelToPin(channel);
    if (pin != -1) {
      servos[channel].attach(pin);
      servoAttached[channel] = true;
    } else {
      Serial.print("Error: No pin mapping for channel ");
      Serial.println(channel);
      return;
    }
  }

  // Set servo angle
  servos[channel].write(angle);
  servoAngles[channel] = angle;

  // Confirm
  Serial.print("OK: Servo ");
  Serial.print(channel);
  Serial.print(" set to ");
  Serial.println(angle);
}

void handleReadServo(String cmd) {
  // Parse: R,channel
  int comma = cmd.indexOf(',');
  if (comma == -1) {
    Serial.println("Error: Invalid read command");
    return;
  }

  int channel = cmd.substring(comma + 1).toInt();

  if (channel < 0 || channel >= MAX_SERVOS) {
    Serial.print("Error: Invalid channel ");
    Serial.println(channel);
    return;
  }

  Serial.print("ANGLE,");
  Serial.print(channel);
  Serial.print(",");
  Serial.println(servoAngles[channel]);
}

void handleReadAnalog(String cmd) {
  // Parse: A,type,pin
  // Types: FSR, CURRENT, TEMP
  int firstComma = cmd.indexOf(',');
  if (firstComma == -1) {
    Serial.println("Error: Invalid analog command");
    return;
  }

  int pin = cmd.substring(firstComma + 1).toInt();
  int value = analogRead(pin);

  Serial.print("ANALOG,");
  Serial.print(pin);
  Serial.print(",");
  Serial.println(value);
}

void centerAllServos() {
  Serial.println("Centering all servos...");

  for (int i = 0; i < MAX_SERVOS; i++) {
    if (servoAttached[i]) {
      servos[i].write(90);
      servoAngles[i] = 90;
      delay(10);
    }
  }

  Serial.println("All servos centered");
}

void relaxAllServos() {
  Serial.println("Relaxing all servos...");

  for (int i = 0; i < MAX_SERVOS; i++) {
    if (servoAttached[i]) {
      servos[i].detach();
      servoAttached[i] = false;
    }
  }

  Serial.println("All servos relaxed");
}

void readAllFSR() {
  Serial.print("FSR:");
  for (int i = 0; i < NUM_FSR; i++) {
    int value = analogRead(FSR_PINS[i]);
    Serial.print(value);
    if (i < NUM_FSR - 1) {
      Serial.print(",");
    }
  }
  Serial.println();
}

void readAllCurrent() {
  Serial.print("CURRENT:");
  for (int i = 0; i < NUM_CURRENT; i++) {
    int value = analogRead(CURRENT_SENSOR_PINS[i]);
    // Convert to current (depends on sensor type)
    float current = (value / 1023.0) * 5.0; // Example conversion
    Serial.print(current);
    if (i < NUM_CURRENT - 1) {
      Serial.print(",");
    }
  }
  Serial.println();
}

void readAllTemperature() {
  Serial.print("TEMP:");
  for (int i = 0; i < NUM_TEMP; i++) {
    int value = analogRead(TEMP_SENSOR_PINS[i]);
    // Convert to temperature (depends on sensor type)
    float temp = (value / 1023.0) * 500.0; // Example conversion for LM35
    Serial.print(temp);
    if (i < NUM_TEMP - 1) {
      Serial.print(",");
    }
  }
  Serial.println();
}

void monitorCurrentSensors() {
  // Check for overcurrent
  static unsigned long lastCheck = 0;
  unsigned long now = millis();

  if (now - lastCheck > 100) { // Check every 100ms
    for (int i = 0; i < NUM_CURRENT; i++) {
      int value = analogRead(CURRENT_SENSOR_PINS[i]);
      float current = (value / 1023.0) * 20.0; // Max 20A

      if (current > 15.0) { // Threshold
        Serial.print("WARNING: High current on sensor ");
        Serial.print(i);
        Serial.print(": ");
        Serial.println(current);
      }
    }
    lastCheck = now;
  }
}

void monitorTemperatureSensors() {
  // Check for overheating
  static unsigned long lastCheck = 0;
  unsigned long now = millis();

  if (now - lastCheck > 1000) { // Check every 1 second
    for (int i = 0; i < NUM_TEMP; i++) {
      int value = analogRead(TEMP_SENSOR_PINS[i]);
      float temp = (value / 1023.0) * 100.0;

      if (temp > 70.0) { // Threshold
        Serial.print("WARNING: High temperature on sensor ");
        Serial.print(i);
        Serial.print(": ");
        Serial.println(temp);

        if (temp > 80.0) {
          emergencyStop = true;
          Serial.println("EMERGENCY: Temperature too high!");
        }
      }
    }
    lastCheck = now;
  }
}

void sendStatus() {
  Serial.println("=== ROBOT STATUS ===");
  Serial.print("Emergency Stop: ");
  Serial.println(emergencyStop ? "ACTIVE" : "OK");

  Serial.print("Attached Servos: ");
  int count = 0;
  for (int i = 0; i < MAX_SERVOS; i++) {
    if (servoAttached[i]) count++;
  }
  Serial.println(count);

  Serial.println("====================");
}

void handleEmergencyStop() {
  // Hold all servos at current position
  digitalWrite(STATUS_LED_PIN, HIGH);

  // Wait for reset command
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd == "RESET") {
      emergencyStop = false;
      digitalWrite(STATUS_LED_PIN, LOW);
      Serial.println("Emergency stop reset");
    }
  }
}

void emergencyStopISR() {
  // Hardware emergency stop button pressed
  emergencyStop = true;
}

int channelToPin(int channel) {
  // Map servo channel to Arduino pin
  // Adjust based on your hardware configuration

  // Using pins 3-13 and 22-53 for servos on Mega
  if (channel >= 0 && channel < 11) {
    return channel + 3; // Pins 3-13
  } else if (channel >= 11 && channel < 32) {
    return channel + 11; // Pins 22-43
  }

  return -1; // Invalid channel
}

void blinkLED(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(STATUS_LED_PIN, HIGH);
    delay(200);
    digitalWrite(STATUS_LED_PIN, LOW);
    delay(200);
  }
}
