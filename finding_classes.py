"""
L2 — Finding Classes: Noun / Verb Technique
=============================================
Demonstrates how we go from a plain-English requirement
to a first-draft class structure in Python.

Requirements used:
  "A Rider can request a Ride from a pickup location to a dropoff location.
   An available Driver with a registered Vehicle can accept the Ride.
   Once the Ride is completed, the system must process the Payment."
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import uuid
@dataclass
class Vehicle:
    plate: str
    model: str
    capacity: int

    def __repr__(self):
        return f"Vehicle({self.model}, Plate: {self.plate})"
class Payment:
    def __init__(self, amount: float, method: str):
        self.amount = amount
        self.method = method
        self.is_successful = False

    # Verb: process
    def process(self) -> bool:
        print(f"[Payment] Processing ${self.amount:.2f} via {self.method}...")
        self.is_successful = True
        return self.is_successful

class Ride:
    def __init__(self, rider: "Rider", pickup: str, dropoff: str):
        self.ride_id = str(uuid.uuid4())[:6].upper()
        self.rider   = rider
        self.pickup  = pickup
        self.dropoff = dropoff
        self.status  = "REQUESTED"
        self.driver: Optional["Driver"] = None
        self.fare:   float = 0.0
        self.payment: Optional[Payment] = None

    def calculate_fare(self) -> float:
        # Simplified fare calculation based on arbitrary string length
        base_fare = 5.0
        distance_factor = len(self.pickup) + len(self.dropoff)
        self.fare = base_fare + (distance_factor * 0.5)
        return self.fare

    # Verb: complete
    def complete(self):
        if self.status != "IN_PROGRESS":
            print(f"Ride {self.ride_id} cannot be completed from status {self.status}.")
            return
            
        self.status = "COMPLETED"
        print(f"\n[Ride {self.ride_id}] Completed at {self.dropoff}.")
        
        # Process payment
        self.payment = Payment(self.fare, "Credit Card")
        self.payment.process()

    def __repr__(self):
        driver_name = self.driver.name if self.driver else "None"
        return (f"Ride(#{self.ride_id} | {self.rider.name} → {driver_name} | "
                f"Status: {self.status} | Fare: ${self.fare:.2f})")
        
class Driver:
    def __init__(self, name: str, license_number: str, vehicle: Vehicle):
        self.name = name
        self.license_number = license_number
        self.vehicle = vehicle
        self.is_available = True
        self.current_ride: Optional[Ride] = None
        self.completed_rides: list[Ride] = []

    # Verb: accept
    def accept_ride(self, ride: Ride):
        if not self.is_available:
            print(f"{self.name} is currently unavailable.")
            return

        self.is_available = False
        self.current_ride = ride
        ride.driver = self
        ride.status = "ACCEPTED"
        print(f"[Driver] {self.name} accepted Ride #{ride.ride_id} in their {self.vehicle.model}.")
        
        # Simulate starting the ride
        ride.status = "IN_PROGRESS"

    def finish_current_ride(self):
        if self.current_ride:
            self.current_ride.complete()
            self.completed_rides.append(self.current_ride)
            self.current_ride = None
            self.is_available = True
            print(f"[Driver] {self.name} is now available again.")

    def __repr__(self):
        return f"Driver({self.name}, Available: {self.is_available})"

class Rider:
    def __init__(self, name: str, email: str):
        self.name  = name
        self.email = email
        self.ride_history: list[Ride] = []

    # Verb: request
    def request_ride(self, pickup: str, dropoff: str) -> Ride:
        print(f"\n[Rider] {self.name} is requesting a ride from '{pickup}' to '{dropoff}'.")
        new_ride = Ride(self, pickup, dropoff)
        new_ride.calculate_fare()
        self.ride_history.append(new_ride)
        return new_ride

    def __repr__(self):
        return f"Rider({self.name})"

if __name__ == "__main__":
    print("═" * 50)
    print("RIDE-HAILING SYSTEM DEMO")
    print("═" * 50)

    # 1. Setup actors
    alice = Rider("Alice", "alice@example.com")
    
    prius = Vehicle("ABC-123", "Toyota Prius", 4)
    bob   = Driver("Bob", "DL-999888", prius)

    # 2. Rider requests a ride
    ride = alice.request_ride("Downtown Hotel", "Airport Terminal 1")
    print(f"  → Estimated Fare: ${ride.fare:.2f}")

    # 3. Driver accepts the ride
    bob.accept_ride(ride)
    
    print("\nStatus mid-ride:")
    print(f"  {ride}")
    print(f"  {bob}")

    # 4. Driver completes the ride
    bob.finish_current_ride()

    print("\nStatus after completion:")
    print(f"  {ride}")
    print(f"  {bob}")
    print(f"  Alice's history: {len(alice.ride_history)} ride(s)")                