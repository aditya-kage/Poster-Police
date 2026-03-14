import machine
import time

# --- HARDWARE CONFIGURATION ---
# I2C for MPU-6050 (Sensor on Collar)
i2c = machine.I2C(0, sda=machine.Pin(0), scl=machine.Pin(1))
MPU_ADDR = 0x68

# Output for Haptic Feedback (Vibration Motor on Waist)
vibrator = machine.Pin(15, machine.Pin.OUT)
led = machine.Pin("LED", machine.Pin.OUT) # On-board Pico LED for debugging

# --- PROJECT PARAMETERS (RS54 Standards) ---
THRESHOLD_ANGLE = 15      # Angle in degrees before considered "slouching"
HYSTERESIS_DELAY = 3      # Time in seconds (The "3-Second Rule")
SAMPLING_RATE = 0.2       # Time between sensor reads (seconds)

def init_mpu6050():
    """Initializes the MPU-6050 sensor via I2C."""
    try:
        i2c.writeto_mem(MPU_ADDR, 0x6B, b'\x00') # Wake up the sensor
        print("RS54: MPU-6050 Initialized Successfully")
    except Exception as e:
        print(f"Error: Sensor not found. Check Collar wiring. {e}")

def get_tilt_angle():
    """Reads raw Accelerometer data and converts to degrees of tilt."""
    try:
        # Read X and Y acceleration data (Simplified for demo)
        data = i2c.readfrom_mem(MPU_ADDR, 0x3B, 6)
        # Note: In your final build, use a full MPU6050 library for precise math
        # This is a placeholder for the logic flow
        y_accel = (data[2] << 8 | data[3])
        if y_accel > 32767: y_accel -= 65536
        
        # Convert raw acceleration to an approximate angle
        # This assumes the sensor is vertical on the collar
        angle = abs(y_accel / 16384.0 * 90) 
        return angle
    except:
        return 0

def run_posture_police():
    print("--- Posture Police RS54: Monitoring Active ---")
    bad_posture_start = None
    
    while True:
        current_angle = get_tilt_angle()
        
        # Check if user is slouching
        if current_angle > THRESHOLD_ANGLE:
            if bad_posture_start is None:
                # User just started slouching
                bad_posture_start = time.time()
            
            # Check the 3-Second Hysteresis Filter
            elapsed_time = time.time() - bad_posture_start
            if elapsed_time >= HYSTERESIS_DELAY:
                # Trigger Haptic Feedback
                vibrator.value(1)
                led.value(1)
                print(f"ALERT: Bad Posture sustained for {int(elapsed_time)}s")
        else:
            # Posture is good, reset the timer and stop vibration
            bad_posture_start = None
            vibrator.value(0)
            led.value(0)
        
        time.sleep(SAMPLING_RATE)

if __name__ == "__main__":
    init_mpu6050()
    run_posture_police()