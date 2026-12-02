"""Jessica's attendance-sized recipe cards and Hoenn-style flavor calculation."""
from collections import Counter

FLAVORS = ("Spicy", "Dry", "Sweet", "Bitter", "Sour")
COLORS = ("Red", "Blue", "Pink", "Green", "Yellow")
# Each listed flavor contributes ten points in the Generation III Berry data.
PANTRY = {
    "cheri": (("Spicy",), 25),
    "chesto": (("Dry",), 25),
    "pecha": (("Sweet",), 25),
    "rawst": (("Bitter",), 25),
    "aspear": (("Sour",), 25),
    "oran": (FLAVORS, 20),
    "sitrus": (FLAVORS, 20),
    "pomeg": (("Spicy", "Sweet", "Bitter"), 20),
    "kelpsy": (("Dry", "Bitter", "Sour"), 20),
    "qualot": (("Spicy", "Sweet", "Sour"), 20),
    "hondew": (("Spicy", "Dry", "Bitter"), 20),
    "grepa": (("Dry", "Sweet", "Sour"), 20),
}
GUIDE = [
    {"id": berry, "name": berry.title(), "flavor": " · ".join(flavors)
     if flavors != FLAVORS else "All five equally"}
    for berry, (flavors, _) in PANTRY.items()
]
ORDERS = {
    "miraidon": (
        "This one likes a dry Pokéblock. I use Chesto, Sitrus, and Pecha. "
        "Seven Berries altogether. Just one Pecha is plenty. "
        "I use twice as many Chesto as Sitrus.",
        {"chesto": 4, "sitrus": 2, "pecha": 1},
    ),
    "plusleminun": (
        "Make this one sweet. I set aside one Oran and one Grepa first. "
        "The other five are Pecha and Qualot. When I lay those out in pairs, "
        "there's one Pecha left over.",
        {"pecha": 3, "qualot": 2, "oran": 1, "grepa": 1},
    ),
    "boltund": (
        "This one's spicy. Start with three Cheri. I use the same number of "
        "Pomeg and Hondew, and one more Oran than Hondew. That fills all seven spots.",
        {"cheri": 3, "pomeg": 1, "hondew": 1, "oran": 2},
    ),
    "luxray": (
        "I need a bitter batch. Save one spot for a Sitrus. Split the other six "
        "evenly between Rawst and Hondew. Now trade one of those Hondew for a Kelpsy. "
        "That's how this one likes it.",
        {"rawst": 3, "hondew": 2, "kelpsy": 1, "sitrus": 1},
    ),
    "raika": (
        "Make this one sour. Set one Qualot aside for the end. For the other six, "
        "every time you put in a Grepa, put in a pair of Aspear with it.",
        {"aspear": 4, "grepa": 2, "qualot": 1},
    ),
}
MAX_TRAINERS = 7

# Each smaller card keeps the guest's signature Berry and a compatible garnish.
# At five and six seats, leave two ingredient counts for the table to deduce.
SMALL_CARDS = {
    "miraidon": ("dry", "chesto", "sitrus", "kelpsy"),
    "plusleminun": ("sweet", "pecha", "oran", "qualot"),
    "boltund": ("spicy", "cheri", "oran", "pomeg"),
    "luxray": ("bitter", "rawst", "sitrus", "hondew"),
    "raika": ("sour", "aspear", "oran", "grepa"),
}


def recipe_for(guest, seats):
    if seats == MAX_TRAINERS:
        return ORDERS[guest]
    if not 1 <= seats < MAX_TRAINERS:
        raise ValueError("A recipe needs one to seven trainers.")
    flavor, main, neutral, accent = SMALL_CARDS[guest]
    intro = f"This guest likes a {flavor} Pokéblock. "
    if seats == 1:
        return intro + "Choose the Berry in the guide with only that flavor.", {main: 1}
    if seats <= 4:
        clue = (f"Set one {neutral.title()} aside. Fill the other "
                f"{'spot' if seats == 2 else 'spots'} with the Berry that tastes only {flavor}.")
        return intro + clue, {main: seats - 1, neutral: 1}
    relation = "equal piles" if seats == 5 else f"two piles, with one more {main.title()} than {neutral.title()}"
    clue = (f"For this batch of {seats}, set aside one {accent.title()}. "
            f"Divide the remaining spots between {main.title()} and {neutral.title()} "
            f"in {relation}.")
    return intro + clue, {main: seats // 2, neutral: (seats - 1) // 2, accent: 1}


def blend(counts, peak_rpm):
    totals = [
        sum(10 * count for berry, count in counts.items() if flavor in PANTRY[berry][0])
        for flavor in FLAVORS
    ]
    net = [total - totals[(i + 1) % len(totals)] for i, total in enumerate(totals)]
    penalty = sum(value < 0 for value in net)
    # Truncate the peak-RPM multiplier to hundredths, then round flavors half up.
    multiplier = 100 + int(peak_rpm * 100 / 333)
    strengths = [((max(0, value - penalty) * multiplier + 50) // 100) for value in net]
    level = max(strengths)
    leaders = [i for i, value in enumerate(strengths) if level and value == level]
    flavor = FLAVORS[leaders[0]] if len(leaders) == 1 else "Mixed"
    color = COLORS[leaders[0]] if len(leaders) == 1 else ("Purple" if level else "Black")
    size = sum(counts.values())
    feel = sum(PANTRY[berry][1] * n for berry, n in counts.items()) // size - size
    return {"flavor": flavor, "color": color, "level": level, "feel": feel,
            "strengths": dict(zip(FLAVORS, strengths))}
