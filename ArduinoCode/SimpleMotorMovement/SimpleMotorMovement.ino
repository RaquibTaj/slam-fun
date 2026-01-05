// Motor pins
int L1 = 2;
int L2 = 3;
int R1 = 4;
int R2 = 5;

// Enable pins (PWM)
int ENA = 9;
int ENB = 10;

void setup() {
  Serial.begin(9600);

  pinMode(L1, OUTPUT);
  pinMode(L2, OUTPUT);
  pinMode(R1, OUTPUT);
  pinMode(R2, OUTPUT);

  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  stopMotors();
}

void loop() {
  if (Serial.available()) {
    char cmd = Serial.read();

    switch (cmd) {
      case 'W': moveForward(); break;
      case 'S': moveBackward(); break;
      case 'A': turnLeft(); break;
      case 'D': turnRight(); break;
      case 'X': stopMotors(); break;
    }
  }
}

/* ==== Motor Functions ==== */

void moveForward() {
  setSpeed(120);
  digitalWrite(L1, HIGH); digitalWrite(L2, LOW);
  digitalWrite(R1, HIGH); digitalWrite(R2, LOW);
  delay(1000);
  stopMotors(); 

}

void moveBackward() {
  setSpeed(120);
  digitalWrite(L1, LOW); digitalWrite(L2, HIGH);
  digitalWrite(R1, LOW); digitalWrite(R2, HIGH);
  delay(1000);
  stopMotors(); 
}

void turnLeft() {
  setSpeed(120);
  digitalWrite(L1, HIGH); digitalWrite(L2, LOW);
  digitalWrite(R1, LOW); digitalWrite(R2, HIGH);
  delay(350); // tune for 90°
  stopMotors();
}

void turnRight() {
  setSpeed(120);
  digitalWrite(L1, LOW); digitalWrite(L2, HIGH);
  digitalWrite(R1, HIGH); digitalWrite(R2, LOW);
  delay(350);
  stopMotors();
}

void stopMotors() {
  digitalWrite(L1, LOW); digitalWrite(L2, LOW);
  digitalWrite(R1, LOW); digitalWrite(R2, LOW);
}

void setSpeed(int speed) {
  analogWrite(ENA, speed);
  analogWrite(ENB, speed);
}
