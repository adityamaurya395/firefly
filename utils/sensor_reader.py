import threading
import json
import time

try:
    import serial
except ImportError:
    serial = None


class ArduinoSensorReader:
    """Reads JSON data from an Arduino over Serial in a background thread."""

    def __init__(self, port="COM11", baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.is_running = False
        self.serial_conn = None
        self.is_connected = False

        # Data we care about
        self.smoke_value = 0
        self.gas_value = 0
        self.temperature = 0.0
        self.humidity = 0.0
        self.shock_state = 0
        self.motion_state = 0
        
        # Hazard evaluation state
        self.hazard_level = "green"
        self.active_hazard = None
        
        # Threat thresholds
        self.smoke_threshold = 700
        self.gas_threshold = 400

        # Callbacks if a threat is detected
        self.on_fire_alert = None
        self.on_gas_alert = None
        self.on_shock_alert = None
        
        self._lock = threading.Lock()

    def start(self):
        self.is_running = True
        t = threading.Thread(target=self._run_loop, daemon=True)
        t.start()

    def stop(self):
        self.is_running = False
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()

    def _run_loop(self):
        # Attempt to open serial connection
        if serial is None:
            print("[Arduino] pyserial is not installed. Run: pip install pyserial")
            self.is_connected = False
            return

        try:
            self.serial_conn = serial.Serial(self.port, self.baudrate, timeout=1)
            print(f"[Arduino] Connected to {self.port} at {self.baudrate} baud")
            self.is_connected = True
        except Exception as e:
            print(f"[Arduino] Failed to connect to {self.port}: {e}")
            self.is_connected = False
            return

        while self.is_running:
            try:
                if self.serial_conn.in_waiting > 0:
                    # Read line and decode
                    line = self.serial_conn.readline().decode('utf-8').strip()
                    if line:
                        self._parse_json(line)
            except Exception as e:
                # Connection might have dropped
                if self.is_connected:
                    print(f"[Arduino] Error reading serial or dropped connection: {e}")
                self.is_connected = False
            
            # Small delay to prevent tight loop if no data
            time.sleep(0.1)

    def _parse_json(self, json_str):
        try:
            data = json.loads(json_str)
            with self._lock:
                self.smoke_value = data.get("smoke", self.smoke_value)
                self.gas_value = data.get("gas", self.gas_value)
                self.temperature = data.get("temperature", self.temperature)
                self.humidity = data.get("humidity", self.humidity)
                self.shock_state = data.get("shock", self.shock_state)
                self.motion_state = data.get("motion", self.motion_state)

            smoke_p = (self.smoke_value / 1000.0) * 100
            gas_p = (self.gas_value / 1000.0) * 100
            print(f"[DEBUG UI] Raw smoke: {self.smoke_value} -> {smoke_p:.1f}%, Raw gas: {self.gas_value} -> {gas_p:.1f}%")
            
            # Evaluate overall hazard safely across threads
            self._evaluate_hazard()

        except json.JSONDecodeError:
            # Ignore malformed JSON strings
            pass
        except Exception as e:
            print(f"[Arduino] JSON parsing error: {e}")

    def _evaluate_hazard(self):
        # 1. Normal thresholds
        temp_breach = self.temperature > 60.0
        smoke_breach = self.smoke_value > 700
        gas_breach = self.gas_value > 400
        shock_breach = self.shock_state == 1
        
        # 2. Critical thresholds
        temp_crit = self.temperature > 80.0
        smoke_crit = self.smoke_value > 1000
        gas_crit = self.gas_value > 600
        
        abnormal_count = sum([temp_breach, smoke_breach, gas_breach, shock_breach])
        
        is_danger = False
        hazard = None
        
        if abnormal_count >= 2 or temp_crit or smoke_crit or gas_crit or shock_breach:
            is_danger = True
            if smoke_crit or (smoke_breach and temp_breach):
                hazard = "fire"
            elif shock_breach:
                hazard = "earthquake"
            elif gas_crit or gas_breach:
                hazard = "gas"
            else:
                hazard = "chemical"
                
        with self._lock:
            if is_danger:
                self.hazard_level = "red"
                self.active_hazard = hazard
            else:
                self.hazard_level = "green"
                self.active_hazard = None

        if is_danger:
            if hazard == "fire" and self.on_fire_alert:
                self.on_fire_alert()
            elif hazard == "gas" and self.on_gas_alert:
                self.on_gas_alert()
            elif hazard == "earthquake" and self.on_shock_alert:
                self.on_shock_alert()

    def get_latest_data(self):
        with self._lock:
            MAX_SMOKE = 1000.0
            MAX_GAS = 1000.0
            
            smoke_percent = (self.smoke_value / MAX_SMOKE) * 100.0
            gas_percent = (self.gas_value / MAX_GAS) * 100.0
            aqi = min(500, 42 + int(smoke_percent) * 2 + int(gas_percent) * 2)

            return {
                "smoke_raw": self.smoke_value,
                "gas_raw": self.gas_value,
                "smoke_percent": smoke_percent,
                "gas_percent": gas_percent,
                "smoke_density": smoke_percent,
                "toxic_gas": gas_percent,
                "aqi": aqi,
                "temperature": self.temperature,
                "humidity": self.humidity,
                "shock": self.shock_state,
                "motion": self.motion_state,
                "connected": self.is_connected,
                "hazard_level": self.hazard_level,
                "active_hazard": self.active_hazard
            }

