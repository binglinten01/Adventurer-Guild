# Website/iot.py

import json
import time
from datetime import datetime
from threading import Thread
import random

class IoTDevice:
    def __init__(self, device_id, name, device_type, status="offline"):
        self.device_id = device_id
        self.name = name
        self.device_type = device_type
        self.status = status
        self.readings = []
        self.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self):
        return {
            "device_id": self.device_id,
            "name": self.name,
            "type": self.device_type,
            "status": self.status,
            "last_update": self.last_update,
            "readings": self.readings[-10:] if self.readings else []
        }

class IoTManager:
    def __init__(self):
        self.devices = {}
        self.simulation_running = False
        self.simulation_thread = None
    
    def add_device(self, device):
        self.devices[device.device_id] = device
        return device
    
    def get_device(self, device_id):
        return self.devices.get(device_id)
    
    def get_all_devices(self):
        return [device.to_dict() for device in self.devices.values()]
    
    def update_device_status(self, device_id, status):
        device = self.get_device(device_id)
        if device:
            device.status = status
            device.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return True
        return False
    
    def add_device_reading(self, device_id, reading_value, reading_type="sensor"):
        device = self.get_device(device_id)
        if device:
            reading = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "value": reading_value,
                "type": reading_type
            }
            device.readings.append(reading)
            device.last_update = reading["timestamp"]
            return True
        return False
    
    def start_simulation(self, socketio):
        """Start a simulation thread that generates random IoT data"""
        if self.simulation_running:
            return False
        
        self.simulation_running = True
        self.simulation_thread = Thread(target=self._run_simulation, args=(socketio,))
        self.simulation_thread.daemon = True
        self.simulation_thread.start()
        return True
    
    def stop_simulation(self):
        """Stop the simulation thread"""
        self.simulation_running = False
        if self.simulation_thread:
            self.simulation_thread.join(timeout=1.0)
            self.simulation_thread = None
        return True
    
    def _run_simulation(self, socketio):
        """Simulate IoT device readings and emit via SocketIO"""
        while self.simulation_running:
            for device_id, device in self.devices.items():
                if device.status == "online":
                    if device.device_type == "temperature":
                        value = round(random.uniform(18.0, 28.0), 1)  # Temperature between 18-28°C
                    elif device.device_type == "humidity":
                        value = round(random.uniform(30.0, 70.0), 1)  # Humidity between 30-70%
                    elif device.device_type == "motion":
                        value = random.choice([0, 0, 0, 1])  # Motion detected 25% of the time
                    elif device.device_type == "light":
                        value = round(random.uniform(200, 800), 0)  # Light level between 200-800 lux
                    else:
                        value = random.randint(0, 100)  # Default range 0-100
                    
                    self.add_device_reading(device_id, value)
                    
                    socketio.emit('iot_reading', {
                        'device_id': device_id,
                        'device_name': device.name,
                        'value': value,
                        'timestamp': datetime.now().strftime("%H:%M:%S")
                    })
            
            # Random status changes (5% chance for each device)
            for device_id, device in self.devices.items():
                if random.random() < 0.05:  # 5% chance
                    new_status = "offline" if device.status == "online" else "online"
                    self.update_device_status(device_id, new_status)
                    socketio.emit('iot_status_change', {
                        'device_id': device_id,
                        'device_name': device.name,
                        'status': new_status
                    })
            
            # Sleep for a bit
            time.sleep(5)  # Update every 5 seconds

# Create a global IoT manager instance
iot_manager = IoTManager()

# Add some default devices
iot_manager.add_device(IoTDevice("temp1", "Living Room Temperature", "temperature", "online"))
iot_manager.add_device(IoTDevice("humid1", "Living Room Humidity", "humidity", "online"))
iot_manager.add_device(IoTDevice("motion1", "Front Door Motion", "motion", "online"))
iot_manager.add_device(IoTDevice("light1", "Kitchen Light", "light", "offline"))