"""
Simulator for mock sensor data, hazard events, and responder data.
Provides realistic-looking data for the GUI prototype.
"""

import random
import time
import threading


class SensorSimulator:
    """Generates mock sensor readings that update over time."""

    def __init__(self):
        self.aqi = 42
        self.temperature = 24.0
        self.crowd_density = 35
        self.connectivity = 100
        self.smoke_density = 0
        self.toxic_gas = 0
        self.hazard_level = "green"  # green, amber, red
        self.active_hazard = None
        self.is_running = False
        self._callbacks = []
        self._lock = threading.Lock()

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def _notify(self):
        for cb in self._callbacks:
            try:
                cb()
            except Exception:
                pass

    def start(self):
        self.is_running = True
        t = threading.Thread(target=self._run_loop, daemon=True)
        t.start()

    def stop(self):
        self.is_running = False

    def _run_loop(self):
        while self.is_running:
            with self._lock:
                self._update_sensors()
                self._evaluate_hazard()
            self._notify()
            time.sleep(2)

    def _update_sensors(self):
        # Gradual drift with occasional spikes
        self.aqi = max(0, min(500, self.aqi + random.randint(-5, 5)))
        self.temperature = max(-10, min(60, self.temperature + random.uniform(-0.5, 0.5)))
        self.crowd_density = max(0, min(100, self.crowd_density + random.randint(-3, 3)))
        self.connectivity = max(0, min(100, self.connectivity + random.randint(-2, 2)))
        self.smoke_density = max(0, min(100, self.smoke_density + random.randint(-1, 1)))
        self.toxic_gas = max(0, min(100, self.toxic_gas + random.randint(-1, 1)))

    def _evaluate_hazard(self):
        if self.aqi > 200 or self.smoke_density > 60 or self.temperature > 45:
            self.hazard_level = "red"
            if self.smoke_density > 60:
                self.active_hazard = "fire"
            elif self.toxic_gas > 50:
                self.active_hazard = "chemical"
            else:
                self.active_hazard = "fire"
        elif self.aqi > 100 or self.crowd_density > 75 or self.temperature > 35:
            self.hazard_level = "amber"
            self.active_hazard = None
        else:
            self.hazard_level = "green"
            self.active_hazard = None

    def trigger_emergency(self, hazard_type="fire"):
        """Manually trigger an emergency for testing."""
        with self._lock:
            self.active_hazard = hazard_type
            self.hazard_level = "red"
            if hazard_type == "fire":
                self.smoke_density = 80
                self.temperature = 55
                self.aqi = 350
            elif hazard_type == "gas":
                self.toxic_gas = 85
                self.aqi = 280
            elif hazard_type == "earthquake":
                self.aqi = 150
            elif hazard_type == "chemical":
                self.toxic_gas = 90
                self.aqi = 300
        self._notify()

    def reset_to_safe(self):
        """Reset all sensors to safe levels."""
        with self._lock:
            self.aqi = 42
            self.temperature = 24.0
            self.crowd_density = 35
            self.connectivity = 100
            self.smoke_density = 0
            self.toxic_gas = 0
            self.hazard_level = "green"
            self.active_hazard = None
        self._notify()

    def get_snapshot(self):
        with self._lock:
            return {
                "aqi": self.aqi,
                "temperature": round(self.temperature, 1),
                "crowd_density": self.crowd_density,
                "connectivity": self.connectivity,
                "smoke_density": self.smoke_density,
                "toxic_gas": self.toxic_gas,
                "hazard_level": self.hazard_level,
                "active_hazard": self.active_hazard,
            }


class SOSSimulator:
    """Simulates SOS dispatch and responder tracking."""

    def __init__(self):
        self.sos_active = False
        self.dispatch_time = None
        self.responder_distance = None
        self.services_notified = False
        self.contacts_notified = False
        self.building_alerted = False

    def trigger_sos(self, callback=None):
        self.sos_active = True
        self.dispatch_time = time.time()
        self.responder_distance = random.uniform(1.5, 5.0)

        def _simulate_dispatch():
            time.sleep(0.5)
            self.services_notified = True
            if callback:
                callback("services")
            time.sleep(0.3)
            self.contacts_notified = True
            if callback:
                callback("contacts")
            time.sleep(0.2)
            self.building_alerted = True
            if callback:
                callback("building")

            # Simulate responder approaching
            while self.sos_active and self.responder_distance > 0.1:
                self.responder_distance = max(0.1, self.responder_distance - random.uniform(0.1, 0.3))
                if callback:
                    callback("proximity")
                time.sleep(1)

        t = threading.Thread(target=_simulate_dispatch, daemon=True)
        t.start()

    def cancel_sos(self):
        self.sos_active = False
        self.services_notified = False
        self.contacts_notified = False
        self.building_alerted = False
        self.responder_distance = None


from utils.pathfinder import get_navigation_map

class EvacSimulator:
    """Simulates evacuation routing data using A* pathfinding."""

    def __init__(self):
        self.distance_to_exit = 0
        self.time_to_safety = 0
        self.current_direction = "→"
        self.current_instruction = "Calculating optimal route..."
        self.route_status = "Scanning environment..."
        self.blocked_zones = []
        self.is_running = False
        self.current_pos = (15, 15)
        self.exit_pos = (70, 70)
        self.path_nodes = []
        self.pil_map = None

    def start(self, callback=None):
        self.is_running = True
        self.current_pos = (15, 15)
        
        # Initial calculation
        try:
            self.pil_map, self.path_nodes = get_navigation_map(self.current_pos, self.exit_pos, "floorplan.png")
            if self.path_nodes:
                self.distance_to_exit = len(self.path_nodes)
                self.time_to_safety = int(self.distance_to_exit * 1.5)
                self.route_status = "Optimal route active"
            else:
                self.route_status = "No path found!"
        except Exception as e:
            print("Pathfinder init error:", e)

        def _simulate():
            while self.is_running and self.path_nodes:
                
                # Fetch next step on the node grid
                next_node = self.path_nodes.pop(0)
                dx = next_node[0] - self.current_pos[0]
                dy = next_node[1] - self.current_pos[1]
                
                # Assign logical direction arrows based on grid vectors (x is row, y is col)
                if dx == 1 and dy == 0:
                    self.current_direction = "↓"
                    self.current_instruction = "Move forward along the corridor"
                elif dx == -1 and dy == 0:
                    self.current_direction = "↑"
                    self.current_instruction = "Move forward"
                elif dx == 0 and dy == 1:
                    self.current_direction = "→"
                    self.current_instruction = "Turn right and proceed"
                elif dx == 0 and dy == -1:
                    self.current_direction = "←"
                    self.current_instruction = "Turn left and proceed"
                else:
                    self.current_direction = "↗"
                    self.current_instruction = "Proceed diagonally"
                
                self.current_pos = next_node
                self.distance_to_exit = len(self.path_nodes)
                self.time_to_safety = int(self.distance_to_exit * 1.0)
                
                # Re-render UI trace map smoothly
                try:
                    self.pil_map, _ = get_navigation_map(self.current_pos, self.exit_pos, "floorplan.png")
                except Exception:
                    pass

                if callback:
                    callback()
                    
                # 1 second equals approx 1 meter/grid-step
                time.sleep(1)
                
            if not self.path_nodes:
                self.current_instruction = "Arrived at Safe Exit!"
                self.current_direction = "✓"

        t = threading.Thread(target=_simulate, daemon=True)
        t.start()

    def stop(self):
        self.is_running = False


class ResponderSimulator:
    """Simulates data for the 'Help Others' responder role."""

    def __init__(self):
        self.alerts = []
        self.is_running = False
        self._generate_initial_alerts()

    def _generate_initial_alerts(self):
        names = ["Aarav M.", "Priya S.", "Rahul K.", "Sneha D.", "Vikram T."]
        hazards = ["fire", "gas", "earthquake", "chemical"]
        floors = ["Ground Floor", "1st Floor", "2nd Floor", "3rd Floor", "Basement"]
        statuses = ["critical", "moderate", "stable"]

        for i in range(3):
            self.alerts.append({
                "id": i + 1,
                "name": names[i],
                "hazard": random.choice(hazards),
                "floor": random.choice(floors),
                "distance": round(random.uniform(0.3, 3.0), 1),
                "status": random.choice(statuses),
                "time_ago": f"{random.randint(1, 10)} min ago",
                "medical_flags": random.choice(["None", "Asthma", "Wheelchair", "Heart condition"]),
            })

    def start(self, callback=None):
        self.is_running = True

        def _simulate():
            names = ["Anita R.", "Deepak V.", "Fatima Z.", "Govind P.", "Harsha N."]
            hazards = ["fire", "gas", "earthquake", "chemical"]
            floors = ["Ground Floor", "1st Floor", "2nd Floor", "3rd Floor", "Basement"]
            while self.is_running:
                time.sleep(random.randint(5, 15))
                if len(self.alerts) < 10:
                    new_alert = {
                        "id": len(self.alerts) + 1,
                        "name": random.choice(names),
                        "hazard": random.choice(hazards),
                        "floor": random.choice(floors),
                        "distance": round(random.uniform(0.2, 4.0), 1),
                        "status": random.choice(["critical", "moderate"]),
                        "time_ago": "Just now",
                        "medical_flags": random.choice(["None", "Asthma", "Wheelchair", "Heart condition"]),
                    }
                    self.alerts.insert(0, new_alert)
                    if callback:
                        callback()

        t = threading.Thread(target=_simulate, daemon=True)
        t.start()

    def stop(self):
        self.is_running = False

    def resolve_alert(self, alert_id):
        self.alerts = [a for a in self.alerts if a["id"] != alert_id]
