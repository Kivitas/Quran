"""Acts of worship and ritual practice."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="worship",
    label="Worship",
    description="Prayer, fasting, zakat, pilgrimage, purity and mosque conduct.",
    keywords=("worship", "ibadah", "salah", "salat", "prayer", "pray", "namaz", "fasting", "fast", "ramadan", "sawm", "zakat", "zakah", "charity", "sadaqah", "hajj", "umrah", "pilgrimage", "wudu", "wudhu", "ablution", "ghusl", "taharah", "purity", "najis", "impurity", "dua", "supplication", "quran", "recitation", "tajweed", "mosque", "masjid", "jumuah", "friday prayer", "sunnah prayer", "taraweeh", "itikaf", "qibla", "adhan", "azan", "islamic holiday", "eid", "ramadan"),
    topics=(
        TopicSeed("salah", "Prayer", ("salah", "salat", "prayer", "pray", "namaz", "jumuah", "taraweeh", "sunnah prayer")),
        TopicSeed("fasting", "Fasting", ("fasting", "fast", "ramadan", "sawm", "itikaf")),
        TopicSeed("zakat", "Zakat and charity", ("zakat", "zakah", "sadaqah", "charity", "nisab")),
        TopicSeed("hajj", "Hajj and Umrah", ("hajj", "umrah", "pilgrimage", "ihram", "tawaf")),
        TopicSeed("purity", "Purity and ablution", ("wudu", "wudhu", "ablution", "ghusl", "taharah", "najis", "impurity")),
        TopicSeed("quran", "Quran recitation", ("quran", "recitation", "tajweed", "memorise quran", "memorize quran")),
        TopicSeed("mosque", "Mosque conduct", ("mosque", "masjid", "adhan", "azan", "qibla", "congregation")),
        TopicSeed("dua", "Supplication", ("dua", "supplication", "dhikr", "zikr")),
        TopicSeed("holidays", "Islamic holidays", ("eid", "ramadan", "ashura", "mawlid", "islamic holiday")),
    ),
    rules="worship.yaml",
)
