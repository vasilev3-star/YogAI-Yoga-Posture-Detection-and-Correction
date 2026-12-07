#include <MMEmotor.h>

#include "include/Configuration.h"

// ----------------------------------------------------
// CONFIGURATION
// ----------------------------------------------------
Configuration CONFIG;

// ----------------------------------------------------
// MOTOR SETUP
// ----------------------------------------------------

// Motor A
MMEmotor MotorA(
  CONFIG.MotorAIN1,
  CONFIG.MotorAIN2,
  CONFIG.MotorPWMA,
  CONFIG.MotorSTBY
);

// Motor B
MMEmotor MotorB(
  CONFIG.MotorBIN1,
  CONFIG.MotorBIN2,
  CONFIG.MotorPWMB,
  CONFIG.MotorSTBY
);

// ----------------------------------------------------
// RADIOLINK RECEIVER
// ----------------------------------------------------

// Physical receiver connections:
//
// CH1 signal -> Arduino A0
// CH3 signal -> Arduino A1
//
// Receiver + -> Arduino 5V
// Receiver - -> Arduino GND

const int STEERING_PIN = A0;   // Receiver CH1
const int THROTTLE_PIN = A1;   // Receiver CH3

// ----------------------------------------------------
// SETTINGS
// ----------------------------------------------------

// Joystick center is approximately 1500
const int LOW_LIMIT  = 1300;
const int HIGH_LIMIT = 1700;

// Motor speeds: 0 - 255
const int DRIVE_SPEED = 150;
const int TURN_SPEED  = 100;

// ----------------------------------------------------
// SETUP
// ----------------------------------------------------

void setup()
{
  Serial.begin(9600);

  pinMode(STEERING_PIN, INPUT);
  pinMode(THROTTLE_PIN, INPUT);

  MotorA.brake();
  MotorB.brake();

  delay(1000);

  Serial.println("RadioLink robot ready");
}

// ----------------------------------------------------
// MAIN LOOP
// ----------------------------------------------------

void loop()
{
  // Read PWM signal from receiver
  unsigned long steering =
    pulseIn(STEERING_PIN, HIGH, 25000);

  unsigned long throttle =
    pulseIn(THROTTLE_PIN, HIGH, 25000);

  // --------------------------------------------------
  // SERIAL MONITOR
  // --------------------------------------------------

  Serial.print("Steering: ");
  Serial.print(steering);

  Serial.print("   Throttle: ");
  Serial.print(throttle);

  // --------------------------------------------------
  // FAILSAFE
  // --------------------------------------------------

  // If either receiver channel disappears,
  // stop the robot immediately.

  if (steering == 0 || throttle == 0)
  {
    MotorA.brake();
    MotorB.brake();

    Serial.println("   NO SIGNAL - STOP");

    delay(20);
    return;
  }

  // --------------------------------------------------
  // FORWARD
  // --------------------------------------------------

  if (throttle > HIGH_LIMIT)
  {
    MotorA.backward(DRIVE_SPEED);
    MotorB.backward(DRIVE_SPEED);

    Serial.println("   FORWARD");
  }

  // --------------------------------------------------
  // REVERSE
  // --------------------------------------------------

  else if (throttle < LOW_LIMIT)
  {
    MotorA.forward(DRIVE_SPEED);
    MotorB.forward(DRIVE_SPEED);

    Serial.println("   REVERSE");
  }

  // --------------------------------------------------
  // RIGHT
  // --------------------------------------------------

  else if (steering > HIGH_LIMIT)
  {
    MotorA.forward(TURN_SPEED);
    MotorB.backward(TURN_SPEED);

    Serial.println("   RIGHT");
  }

  // --------------------------------------------------
  // LEFT
  // --------------------------------------------------

  else if (steering < LOW_LIMIT)
  {
    MotorA.backward(TURN_SPEED);
    MotorB.forward(TURN_SPEED);

    Serial.println("   LEFT");
  }

  // --------------------------------------------------
  // STOP
  // --------------------------------------------------

  else
  {
    MotorA.brake();
    MotorB.brake();

    Serial.println("   STOP");
  }

  delay(20);
}
