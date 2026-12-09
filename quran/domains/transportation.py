"""Transport, driving and travel logistics."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="transportation",
    label="Transportation",
    description="Driving, public transport, vehicle ownership and transport services.",
    keywords=("transport", "transportation", "driving", "drive", "car", "vehicle", "motorbike", "motorcycle", "bicycle", "bus", "train", "taxi", "uber", "lyft", "ride sharing", "rideshare", "truck", "lorry", "shipping", "freight", "delivery", "driver", "licence", "license", "traffic", "parking", "fuel", "petrol", "insurance for car", "ride-hailing"),
    topics=(
        TopicSeed("driving", "Driving", ("driving", "drive", "car", "vehicle", "licence", "traffic")),
        TopicSeed("public_transport", "Public transport", ("bus", "train", "metro", "subway", "tram")),
        TopicSeed("ride_hailing", "Ride-hailing work", ("uber", "lyft", "taxi", "ride sharing", "rideshare", "ride-hailing", "driver")),
        TopicSeed("freight", "Freight and delivery", ("truck", "lorry", "freight", "delivery", "shipping", "courier")),
        TopicSeed("ownership", "Vehicle ownership", ("buy a car", "car loan", "car insurance", "lease a car")),
    ),
    rules="transportation.yaml",
)
