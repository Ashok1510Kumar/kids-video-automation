#!/usr/bin/env python3
"""
CURATED 2.5D PARABLE STORY BANK
Used as fallback or initial seed stories when generating 60-75s vertical parables.
Every story follows the strict 5-part structure (Hook, Setup, Twist, Resolution, Ending),
150-180 words narration, short sentences (<=12 words), 12-16 scenes (4-6s each).
"""

PARABLE_SEEDS = [
    "The two farmers and the seed",
    "The fisherman who sold fish vs. the one who taught fishing",
    "The bucket with a hole",
    "The king's three coins",
    "The race between the rabbit and the clock",
    "Two villagers, one bridge",
    "The merchant and the donkey with heavy bags",
]

THEMES = [
    "money",
    "discipline",
    "luck vs effort",
    "friendship",
    "patience",
    "risk",
    "education",
    "time",
]

CURATED_PARABLES = [
    {
        "title": "The Two Farmers and the Seed",
        "theme": "patience",
        "lesson": "Real wealth grows slowly under the soil before anyone can see it.",
        "narration": (
            "Why do most people quit right before their biggest breakthrough? "
            "Two villagers received identical golden seeds from a wise elder. "
            "The rich man planted his near the bustling market square. "
            "The poor man walked to a quiet hill with rich soil. "
            "Every morning, the rich man watered his patch for five days. "
            "Nothing broke through the dirt. "
            "He grew impatient and dug up the soil to look. "
            "He saw only a tiny pale sprout and threw it away. "
            "Meanwhile, the poor man watered his hill in silence every dawn. "
            "Week after week, the village chickens scratched around bare earth. "
            "Neighbors laughed at his empty, muddy field. "
            "Then on day forty, green shoots pierced the morning mist. "
            "Within one season, a massive orchard towered over the whole village. "
            "Roots always grow in darkness before fruit ever sees the sun. "
            "Are you digging up your seeds too early?"
        ),
        "youtube_title": "Why Most People Quit Too Early 🌱 | The Two Farmers Parable #Shorts #Mindset",
        "description": (
            "What separates someone who builds lasting wealth from someone who gives up?\n\n"
            "Watch the parable of The Two Farmers and the Golden Seed — a timeless story about patience, discipline, and unseen growth.\n\n"
            "👇 Question for you: Are you watering your roots right now, or digging them up?\n\n"
            "#Shorts #Parable #Mindset #Patience #MoneyLessons #Storytelling #LifeLessons #Wisdom"
        ),
        "hashtags": ["#Shorts", "#Parable", "#Mindset", "#Patience", "#LifeLessons", "#Money", "#Story"],
        "scenes": [
            {"id": 1, "duration_sec": 4.5, "narration": "Why do most people quit right before their biggest breakthrough?", "visual": "Golden hour cobblestone village square, Poor man and Rich man facing camera curiously", "camera": "slow push-in", "setting": "village", "characters": ["Poor man", "Rich man"], "prop": "seeds", "mood": "wise"},
            {"id": 2, "duration_sec": 4.5, "narration": "Two villagers received identical golden seeds from a wise elder.", "visual": "Wooden barrel table between Poor man and Rich man with glowing golden seeds", "camera": "pan", "setting": "village", "characters": ["Poor man", "Rich man"], "prop": "seeds", "mood": "calm"},
            {"id": 3, "duration_sec": 4.5, "narration": "The rich man planted his near the bustling market square.", "visual": "Rich man in green coat and monocle proudly dropping seeds beside market stalls", "camera": "slow push-in", "setting": "market", "characters": ["Rich man", "Woman"], "prop": "seeds", "mood": "calm"},
            {"id": 4, "duration_sec": 4.5, "narration": "The poor man walked to a quiet hill with rich soil.", "visual": "Poor man in flat brown cap walking across open golden farmland carrying seeds", "camera": "pan", "setting": "farm", "characters": ["Poor man"], "prop": "seeds", "mood": "calm"},
            {"id": 5, "duration_sec": 4.5, "narration": "Every morning, the rich man watered his patch for five days.", "visual": "Rich man pouring water from wooden bucket over dry soil patch", "camera": "slow push-in", "setting": "market", "characters": ["Rich man"], "prop": "bucket", "mood": "calm"},
            {"id": 6, "duration_sec": 4.0, "narration": "Nothing broke through the dirt.", "visual": "Top-down look at bare brown earth beside cobblestone path with one orange hen watching", "camera": "top-down", "setting": "market", "characters": ["Chickens"], "prop": "seeds", "mood": "tension"},
            {"id": 7, "duration_sec": 4.5, "narration": "He grew impatient and dug up the soil to look.", "visual": "Rich man frowning angrily, eyebrows furrowed, digging hurriedly in bare soil", "camera": "slow push-in", "setting": "market", "characters": ["Rich man"], "prop": "seeds", "mood": "tension"},
            {"id": 8, "duration_sec": 5.0, "narration": "He saw only a tiny pale sprout and threw it away.", "visual": "Rich man tossing a fragile sprout beside wooden barrels in frustration", "camera": "pan", "setting": "market", "characters": ["Rich man", "Chickens"], "prop": "sprout", "mood": "tension"},
            {"id": 9, "duration_sec": 5.0, "narration": "Meanwhile, the poor man watered his hill in silence every dawn.", "visual": "Poor man calmly tending soil on quiet golden farm under fluffy clouds", "camera": "slow push-in", "setting": "farm", "characters": ["Poor man"], "prop": "bucket", "mood": "calm"},
            {"id": 10, "duration_sec": 4.5, "narration": "Week after week, the village chickens scratched around bare earth.", "visual": "White hen and orange hen pecking beside empty farm rows", "camera": "pan", "setting": "farm", "characters": ["Chickens", "Poor man"], "prop": "seeds", "mood": "calm"},
            {"id": 11, "duration_sec": 4.5, "narration": "Neighbors laughed at his empty, muddy field.", "visual": "Rich man and Woman pointing and chuckling across wooden fence while Poor man stays calm", "camera": "pan", "setting": "village", "characters": ["Rich man", "Woman", "Poor man"], "prop": "barrel", "mood": "tension"},
            {"id": 12, "duration_sec": 5.0, "narration": "Then on day forty, green shoots pierced the morning mist.", "visual": "Vibrant emerald green shoots bursting upward in golden hour sunlight", "camera": "slow push-in", "setting": "farm", "characters": ["Poor man"], "prop": "orchard", "mood": "triumph"},
            {"id": 13, "duration_sec": 5.0, "narration": "Within one season, a massive orchard towered over the whole village.", "visual": "Lush fruit trees full of warm orange fruit behind smiling Poor man and amazed Woman", "camera": "slow push-in", "setting": "farm", "characters": ["Poor man", "Woman", "Chickens"], "prop": "orchard", "mood": "triumph"},
            {"id": 14, "duration_sec": 5.5, "narration": "Roots always grow in darkness before fruit ever sees the sun. Are you digging up your seeds too early?", "visual": "Golden hour wide portrait of Poor man beside abundant orchard and glowing horizon", "camera": "slow push-in", "setting": "farm", "characters": ["Poor man", "Chickens"], "prop": "orchard", "mood": "wise"},
        ],
    },
    {
        "title": "The Bucket With a Hole",
        "theme": "money",
        "lesson": "Earning more cannot fix a leak in your habits.",
        "narration": (
            "Why do high earners still end up broke every month? "
            "Two neighbors fetched water from the village well each morning. "
            "The rich man carried a shiny brass bucket. "
            "Unknown to him, a tiny crack hid near the rim. "
            "The poor man carried a plain wooden bucket patched with clay. "
            "Each dawn, the rich man bragged about his speed and larger loads. "
            "He sprinted back and forth twice as fast as anyone else. "
            "Yet by sunset, his large stone barrel was barely half full. "
            "Water dripped steadily onto the cobblestones with every hurried step. "
            "He blamed the well and bought an even bigger bucket. "
            "Still, the bigger bucket only spilled twice as fast. "
            "Meanwhile, the poor man checked his clay patch every single night. "
            "By winter, his humble wooden barrel overflowed with clean water. "
            "More income never fixes a leaking bucket. "
            "What small leak is draining your life right now?"
        ),
        "youtube_title": "Why Making More Money Keeps You Broke 🪣 | The Leaking Bucket Parable #Shorts",
        "description": (
            "If you feel like you work twice as hard but never get ahead, watch this story.\n\n"
            "The Parable of The Bucket With a Hole teaches why fixing habits matters more than chasing bigger buckets.\n\n"
            "👇 Comment below: What small leak is draining your time or money right now?\n\n"
            "#Shorts #Parable #MoneyMindset #PersonalFinance #LifeLessons #Wisdom #Storytelling"
        ),
        "hashtags": ["#Shorts", "#Parable", "#MoneyMindset", "#Finance", "#LifeLessons", "#Wisdom"],
        "scenes": [
            {"id": 1, "duration_sec": 4.5, "narration": "Why do high earners still end up broke every month?", "visual": "Rich man shaking empty pocket beside cobblestone village fountain at golden hour", "camera": "slow push-in", "setting": "village", "characters": ["Rich man"], "prop": "bucket", "mood": "wise"},
            {"id": 2, "duration_sec": 4.5, "narration": "Two neighbors fetched water from the village well each morning.", "visual": "Poor man and Rich man walking toward village stone well past chickens", "camera": "pan", "setting": "village", "characters": ["Poor man", "Rich man", "Chickens"], "prop": "bucket", "mood": "calm"},
            {"id": 3, "duration_sec": 4.5, "narration": "The rich man carried a shiny brass bucket.", "visual": "Rich man with monocle proudly lifting gleaming golden-yellow bucket", "camera": "slow push-in", "setting": "village", "characters": ["Rich man"], "prop": "bucket", "mood": "calm"},
            {"id": 4, "duration_sec": 4.5, "narration": "Unknown to him, a tiny crack hid near the rim.", "visual": "Close look at water droplets leaking from seam of bucket onto cobblestones", "camera": "top-down", "setting": "village", "characters": ["Rich man"], "prop": "leaking_bucket", "mood": "tension"},
            {"id": 5, "duration_sec": 4.5, "narration": "The poor man carried a plain wooden bucket patched with clay.", "visual": "Poor man carefully inspecting sturdy brown wooden bucket", "camera": "slow push-in", "setting": "village", "characters": ["Poor man"], "prop": "bucket", "mood": "calm"},
            {"id": 6, "duration_sec": 5.0, "narration": "Each dawn, the rich man bragged about his speed and larger loads.", "visual": "Rich man gesturing boastfully to Woman by market stalls", "camera": "pan", "setting": "market", "characters": ["Rich man", "Woman"], "prop": "leaking_bucket", "mood": "calm"},
            {"id": 7, "duration_sec": 4.5, "narration": "He sprinted back and forth twice as fast as anyone else.", "visual": "Rich man hustling hurriedly down cobblestone street dripping water", "camera": "pan", "setting": "village", "characters": ["Rich man", "Chickens"], "prop": "leaking_bucket", "mood": "tension"},
            {"id": 8, "duration_sec": 4.5, "narration": "Yet by sunset, his large stone barrel was barely half full.", "visual": "Rich man staring stunned into half-empty wooden barrel at dusk", "camera": "slow push-in", "setting": "village", "characters": ["Rich man"], "prop": "barrel", "mood": "tension"},
            {"id": 9, "duration_sec": 4.5, "narration": "Water dripped steadily onto the cobblestones with every hurried step.", "visual": "Puddles glistening along the golden-lit stones as white hen drinks", "camera": "top-down", "setting": "village", "characters": ["Chickens"], "prop": "leaking_bucket", "mood": "tension"},
            {"id": 10, "duration_sec": 4.5, "narration": "He blamed the well and bought an even bigger bucket.", "visual": "Rich man paying coins at market stall for oversized bucket", "camera": "slow push-in", "setting": "market", "characters": ["Rich man", "Woman"], "prop": "coins", "mood": "tension"},
            {"id": 11, "duration_sec": 4.5, "narration": "Still, the bigger bucket only spilled twice as fast.", "visual": "Rich man sweating under heavy leaking bucket splashing cobblestones", "camera": "pan", "setting": "village", "characters": ["Rich man"], "prop": "leaking_bucket", "mood": "tension"},
            {"id": 12, "duration_sec": 5.0, "narration": "Meanwhile, the poor man checked his clay patch every single night.", "visual": "Poor man sealing wooden seams cleanly beside glowing lantern and barrels", "camera": "slow push-in", "setting": "village", "characters": ["Poor man"], "prop": "bucket", "mood": "calm"},
            {"id": 13, "duration_sec": 5.0, "narration": "By winter, his humble wooden barrel overflowed with clean water.", "visual": "Poor man smiling calmly beside brimming wooden barrel in warm sunlight", "camera": "slow push-in", "setting": "village", "characters": ["Poor man", "Woman"], "prop": "barrel", "mood": "triumph"},
            {"id": 14, "duration_sec": 5.5, "narration": "More income never fixes a leaking bucket. What small leak is draining your life right now?", "visual": "Wide golden-hour view of calm Poor man and overflowing barrel", "camera": "slow push-in", "setting": "village", "characters": ["Poor man", "Chickens"], "prop": "barrel", "mood": "wise"},
        ],
    },
    {
        "title": "The King's Three Coins",
        "theme": "risk",
        "lesson": "Security comes from putting skills to work, not hiding gold under floorboards.",
        "narration": (
            "What happens when fear controls how you handle money? "
            "Before a long journey, a wise king summoned three village workers. "
            "He placed one shining gold coin in each person's hand. "
            "Use this wisely until I return, the king declared. "
            "The first villager bought grain and baked bread for the busy market. "
            "Soon his single coin multiplied into five bright gold pieces. "
            "The second villager repaired an old wooden bridge and collected small tolls. "
            "Her single coin grew steadily into three shining coins. "
            "But the third villager panicked about losing his treasure to thieves. "
            "He dug a deep hole behind his barn and buried the coin. "
            "When the king returned, two villagers presented thriving baskets of gold. "
            "The third handed back one dusty, unchanged coin with trembling hands. "
            "The king shook his head sadly at the wasted season. "
            "Money hidden in fear never learns how to grow. "
            "Are you burying your potential to stay comfortable?"
        ),
        "youtube_title": "What Fear Does To Your Money 🪙 | The King's Three Coins #Shorts #Mindset",
        "description": (
            "Playing it too safe can be the riskiest choice of all.\n\n"
            "Discover the lesson inside The King's Three Coins — why courage and usefulness always beat hiding in fear.\n\n"
            "👇 Question: What talent or coin are you keeping buried right now?\n\n"
            "#Shorts #Parable #Money #Risk #Mindset #LifeLessons #Wisdom"
        ),
        "hashtags": ["#Shorts", "#Parable", "#Money", "#Risk", "#Mindset", "#Wisdom"],
        "scenes": [
            {"id": 1, "duration_sec": 4.5, "narration": "What happens when fear controls how you handle money?", "visual": "Cobblestone courtyard at sunset with glowing gold coin floating in warm light", "camera": "slow push-in", "setting": "village", "characters": ["Poor man", "Rich man"], "prop": "coins", "mood": "wise"},
            {"id": 2, "duration_sec": 4.5, "narration": "Before a long journey, a wise king summoned three village workers.", "visual": "Rich man in green coat, Woman in green dress, and Poor man standing attentively", "camera": "pan", "setting": "village", "characters": ["Rich man", "Woman", "Poor man"], "prop": "coins", "mood": "calm"},
            {"id": 3, "duration_sec": 4.5, "narration": "He placed one shining gold coin in each person's hand.", "visual": "Three golden coins gleaming on top of a wooden barrel", "camera": "top-down", "setting": "village", "characters": ["Poor man", "Woman", "Rich man"], "prop": "coins", "mood": "calm"},
            {"id": 4, "duration_sec": 4.5, "narration": "Use this wisely until I return, the king declared.", "visual": "Villagers nodding thoughtfully under painted sky with fluffy clouds", "camera": "slow push-in", "setting": "village", "characters": ["Rich man", "Woman", "Poor man"], "prop": "coins", "mood": "calm"},
            {"id": 5, "duration_sec": 5.0, "narration": "The first villager bought grain and baked bread for the busy market.", "visual": "Woman selling warm golden loaves beside wooden market barrels", "camera": "pan", "setting": "market", "characters": ["Woman", "Chickens"], "prop": "barrel", "mood": "calm"},
            {"id": 6, "duration_sec": 4.5, "narration": "Soon his single coin multiplied into five bright gold pieces.", "visual": "Stack of five shining gold coins gleaming on rustic market counter", "camera": "slow push-in", "setting": "market", "characters": ["Woman"], "prop": "coins", "mood": "triumph"},
            {"id": 7, "duration_sec": 5.0, "narration": "The second villager repaired an old wooden bridge and collected small tolls.", "visual": "Poor man hammering timber planks cleanly on scenic village river bridge", "camera": "pan", "setting": "bridge", "characters": ["Poor man"], "prop": "bridge", "mood": "calm"},
            {"id": 8, "duration_sec": 4.5, "narration": "Her single coin grew steadily into three shining coins.", "visual": "Villagers happily crossing sturdy bridge while coins stack beside lantern", "camera": "slow push-in", "setting": "bridge", "characters": ["Poor man", "Woman"], "prop": "coins", "mood": "triumph"},
            {"id": 9, "duration_sec": 4.5, "narration": "But the third villager panicked about losing his treasure to thieves.", "visual": "Rich man looking nervously left and right clutching one coin tightly", "camera": "slow push-in", "setting": "farm", "characters": ["Rich man"], "prop": "coins", "mood": "tension"},
            {"id": 10, "duration_sec": 4.5, "narration": "He dug a deep hole behind his barn and buried the coin.", "visual": "Rich man kneeling beside farm barrel covering coin in dark dirt", "camera": "top-down", "setting": "farm", "characters": ["Rich man", "Chickens"], "prop": "coins", "mood": "tension"},
            {"id": 11, "duration_sec": 5.0, "narration": "When the king returned, two villagers presented thriving baskets of gold.", "visual": "Poor man and Woman standing proudly with stacked coins at village square", "camera": "pan", "setting": "village", "characters": ["Poor man", "Woman"], "prop": "coins", "mood": "triumph"},
            {"id": 12, "duration_sec": 4.5, "narration": "The third handed back one dusty, unchanged coin with trembling hands.", "visual": "Rich man slumped nervously holding one dull dusty coin", "camera": "slow push-in", "setting": "village", "characters": ["Rich man"], "prop": "coins", "mood": "tension"},
            {"id": 13, "duration_sec": 4.5, "narration": "The king shook his head sadly at the wasted season.", "visual": "Quiet dusk cobblestone street with barrels and lowered eyes", "camera": "slow push-in", "setting": "village", "characters": ["Rich man", "Poor man"], "prop": "coins", "mood": "wise"},
            {"id": 14, "duration_sec": 5.5, "narration": "Money hidden in fear never learns how to grow. Are you burying your potential to stay comfortable?", "visual": "Golden sunset silhouette across village bridge and market barrels", "camera": "slow push-in", "setting": "village", "characters": ["Poor man", "Woman"], "prop": "coins", "mood": "wise"},
        ],
    },
    {
        "title": "The Fisherman Who Sold vs Taught",
        "theme": "education",
        "lesson": "Skills outlast luck because knowledge cannot be stolen.",
        "narration": (
            "What would you choose: ten gold coins or one simple skill? "
            "Two brothers lived beside a quiet village river. "
            "Every afternoon, the rich brother bought fresh fish from travelers. "
            "He resold them in the market for quick silver coins. "
            "People praised his sharp suits and full wooden barrels. "
            "Meanwhile, the poor brother sat with an old captain repairing nets. "
            "He spent months learning currents, tides, and carving wooden hooks. "
            "One autumn, heavy storms forced every merchant ship to leave. "
            "No fish arrived at the village market for three whole weeks. "
            "The rich brother's barrels sat dry and silent under the sun. "
            "He spent his last coins just buying bread from neighbors. "
            "That very morning, the poor brother walked down to the river. "
            "Reading the calm eddies, he cast his handmade net and fed his family. "
            "A gift feeds today, but a skill feeds forever. "
            "What skill are you practicing right now?"
        ),
        "youtube_title": "10 Gold Coins vs 1 Simple Skill 🎣 | Village River Parable #Shorts #Education",
        "description": (
            "When storms shut down easy shortcuts, only real skills survive.\n\n"
            "Watch this timeless animated parable on the difference between chasing quick profits and mastering a craft.\n\n"
            "👇 Comment: What skill are you building this month?\n\n"
            "#Shorts #Parable #Education #Skills #Mindset #LifeLessons #Wisdom"
        ),
        "hashtags": ["#Shorts", "#Parable", "#Education", "#Skills", "#Mindset", "#Wisdom"],
        "scenes": [
            {"id": 1, "duration_sec": 4.5, "narration": "What would you choose: ten gold coins or one simple skill?", "visual": "Golden coins hovering opposite a wooden fishing rod beside tranquil river", "camera": "slow push-in", "setting": "river", "characters": ["Poor man", "Rich man"], "prop": "fish", "mood": "wise"},
            {"id": 2, "duration_sec": 4.5, "narration": "Two brothers lived beside a quiet village river.", "visual": "Poor man and Rich man standing along cobblestone riverbank at golden hour", "camera": "pan", "setting": "river", "characters": ["Poor man", "Rich man"], "prop": "fish", "mood": "calm"},
            {"id": 3, "duration_sec": 4.5, "narration": "Every afternoon, the rich brother bought fresh fish from travelers.", "visual": "Rich man handing coins beside river dock to gather baskets of fish", "camera": "slow push-in", "setting": "river", "characters": ["Rich man", "Woman"], "prop": "coins", "mood": "calm"},
            {"id": 4, "duration_sec": 4.5, "narration": "He resold them in the market for quick silver coins.", "visual": "Rich man grinning behind busy market stall lined with barrels", "camera": "pan", "setting": "market", "characters": ["Rich man", "Woman", "Chickens"], "prop": "fish", "mood": "calm"},
            {"id": 5, "duration_sec": 4.5, "narration": "People praised his sharp suits and full wooden barrels.", "visual": "Rich man adjusting gold monocle smugly beside overflowing barrels", "camera": "slow push-in", "setting": "market", "characters": ["Rich man"], "prop": "barrel", "mood": "calm"},
            {"id": 6, "duration_sec": 5.0, "narration": "Meanwhile, the poor brother sat with an old captain repairing nets.", "visual": "Poor man patiently weaving cord beside wooden river post", "camera": "slow push-in", "setting": "river", "characters": ["Poor man"], "prop": "fish", "mood": "calm"},
            {"id": 7, "duration_sec": 4.5, "narration": "He spent months learning currents, tides, and carving wooden hooks.", "visual": "Top-down look at swirling golden water currents and wooden craft tools", "camera": "top-down", "setting": "river", "characters": ["Poor man"], "prop": "fish", "mood": "calm"},
            {"id": 8, "duration_sec": 4.5, "narration": "One autumn, heavy storms forced every merchant ship to leave.", "visual": "Moody orange-slate clouds drifting over empty river dock", "camera": "pan", "setting": "river", "characters": ["Chickens"], "prop": "barrel", "mood": "tension"},
            {"id": 9, "duration_sec": 4.5, "narration": "No fish arrived at the village market for three whole weeks.", "visual": "Empty cobblestone market square with shuttered stalls and anxious Woman", "camera": "pan", "setting": "market", "characters": ["Woman", "Rich man"], "prop": "barrel", "mood": "tension"},
            {"id": 10, "duration_sec": 4.5, "narration": "The rich brother's barrels sat dry and silent under the sun.", "visual": "Rich man peering worriedly into empty wooden barrels", "camera": "slow push-in", "setting": "market", "characters": ["Rich man"], "prop": "barrel", "mood": "tension"},
            {"id": 11, "duration_sec": 4.5, "narration": "He spent his last coins just buying bread from neighbors.", "visual": "Rich man handing over his last coin with slouched shoulders", "camera": "slow push-in", "setting": "market", "characters": ["Rich man", "Woman"], "prop": "coins", "mood": "tension"},
            {"id": 12, "duration_sec": 5.0, "narration": "That very morning, the poor brother walked down to the river.", "visual": "Poor man striding calmly to sunlit dock with wooden fishing rod", "camera": "pan", "setting": "river", "characters": ["Poor man"], "prop": "fish", "mood": "calm"},
            {"id": 13, "duration_sec": 5.0, "narration": "Reading the calm eddies, he cast his handmade net and fed his family.", "visual": "Bright fish leaping out of shimmering golden water beside smiling Poor man and Woman", "camera": "slow push-in", "setting": "river", "characters": ["Poor man", "Woman"], "prop": "fish", "mood": "triumph"},
            {"id": 14, "duration_sec": 5.5, "narration": "A gift feeds today, but a skill feeds forever. What skill are you practicing right now?", "visual": "Peaceful golden-hour river portrait with Poor man, Woman, and village bridge", "camera": "slow push-in", "setting": "river", "characters": ["Poor man", "Woman", "Chickens"], "prop": "fish", "mood": "wise"},
        ],
    },
]
