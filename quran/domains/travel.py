"""Travel, tourism and residence abroad."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="travel",
    label="Travel",
    description="Travel, tourism, pilgrimage travel and living abroad.",
    keywords=("travel", "travelling", "traveling", "trip", "journey", "tourism", "tourist", "vacation", "holiday", "flight", "airport", "hotel", "visa", "passport", "abroad", "immigration", "migration", "expat", "residence permit", "umrah", "hajj travel", "backpacking", "cruise", "destination", "visit", "visiting"),
    topics=(
        TopicSeed("tourism", "Tourism", ("tourism", "tourist", "vacation", "holiday", "resort")),
        TopicSeed("travel_logistics", "Travel logistics", ("flight", "airport", "hotel", "visa", "passport", "booking")),
        TopicSeed("abroad", "Living abroad", ("abroad", "immigration", "migration", "expat", "residence permit")),
        TopicSeed("pilgrimage_travel", "Pilgrimage travel", ("umrah", "hajj", "pilgrimage")),
    ),
    rules="travel.yaml",
)
