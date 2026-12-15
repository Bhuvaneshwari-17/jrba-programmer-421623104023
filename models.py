"""Parcel classes and the Hub for Vaigai Parcel Service."""
import math
import re


class InvalidStatusError(Exception):
    """Raised when a parcel status change is not allowed."""


class Parcel:
    """Base parcel with validation, status tracking and a charge() to override."""

    service = "base"
    _ID_PATTERN = re.compile(r"VPS\d{4}")
    _NEXT_STATUS = {
        "BOOKED": "IN_TRANSIT",
        "IN_TRANSIT": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not self._ID_PATTERN.fullmatch(parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id!r} (use VPS and 4 digits)")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender must not be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination must not be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Weight must be a number: {weight_kg!r}")
        if not 0 < weight_kg <= 30:
            raise ValueError(f"Weight must be more than 0 and at most 30 kg: {weight_kg}")
        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Weight rounded up to the next whole kg, minimum 1 kg."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return the charge in rupees; each subclass overrides this."""
        raise NotImplementedError("Use a service subclass such as StandardParcel")

    def _change_status(self, new_status):
        self.status = new_status
        self.history.append(new_status)

    def advance(self):
        """Move to the next status in the delivery chain."""
        if self.status not in self._NEXT_STATUS:
            raise InvalidStatusError(f"Cannot advance a {self.status} parcel")
        self._change_status(self._NEXT_STATUS[self.status])

    def mark_returned(self):
        """Mark as RETURNED; only allowed from IN_TRANSIT or OUT_FOR_DELIVERY."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return a {self.status} parcel")
        self._change_status("RETURNED")

    def to_dict(self):
        """Return the parcel as a plain dict."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return (f"{type(self).__name__}({self.parcel_id!r}, {self.destination!r}, "
                f"{self.weight_kg} kg, {self.status})")


class StandardParcel(Parcel):
    """Rs 40 + Rs 20 per billable kg."""

    service = "standard"

    def charge(self):
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Rs 60 + Rs 30 per billable kg."""

    service = "express"

    def charge(self):
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Standard charge plus Rs 25 handling."""

    service = "fragile"

    def charge(self):
        return super().charge() + 25


SERVICE_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Return the right Parcel subclass for the service name (case/space-insensitive)."""
    name = str(service).strip()
    parcel_class = SERVICE_CLASSES.get(name.lower())
    if parcel_class is None:
        raise ValueError(f"Unknown service: {name}")
    return parcel_class(parcel_id, sender, destination, weight_kg)


class Hub:
    """A hub that stores parcels by parcel_id."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel; a repeated id raises ValueError."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with this id, or None."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels for a destination, in the order added."""
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        """Return {status: number of parcels}."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Sum of charges, not counting RETURNED parcels."""
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
