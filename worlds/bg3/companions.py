"""
Companion shuffle: per seed, each recruitable companion gets another
companion's camp outfit (body + shoes + underwear) and a random starting class.

Nothing here affects generation. The roll is sent in slot_data as
"companion_shuffle" and the mod applies it when a companion is recruited for
the first time (Lua: PROC_CheckFirstTimeRecruited listener). A mod build that
doesn't know the key ignores it. The two halves are gated by the
randomize_companion_classes / randomize_companion_clothes options; see
BG3World.get_companion_shuffle for how a disabled half is dropped.

The class change works by pointing the companion's Origin record at the rolled
class/subclass right before the game's own RequestInitialLevel runs, so the
engine builds level 1 itself and fills the level-1 choices (skills, cantrips,
fighting style, ...) from the generic per-class DefaultValues tables - the
same defaults hirelings and character creation use.

UUIDs are from Patch 8 ClassDescriptions.lsx (Shared + GustavX).
"""
from random import Random
from typing import Any

# Keys are the names the Lua side uses to find each companion's character,
# origin record and camp-outfit templates.
COMPANIONS = (
    "Shadowheart", "Laezel", "Astarion", "Gale", "Wyll",
    "Karlach", "Minthara", "Halsin", "Jaheira", "Minsc",
)

# class name -> (class UUID, {subclass name: subclass UUID})
CLASSES: dict[str, tuple[str, dict[str, str]]] = {
    "Barbarian": ("d8cadb42-0ff9-4049-afaf-e5d78d06a399", {
        "Berserker": "32eee7d8-1b2f-4de5-b9ee-78fbd286c6ef",
        "Wildheart": "2e585948-d775-451d-b58b-15b75321d11e",
        "Wild Magic": "d6bf00fc-3518-4d63-ba8b-03532c1abc4d",
        "Giants": "07234f31-c239-4a57-aeb4-868f3e1a318e",
    }),
    "Bard": ("92cd50b6-eb1b-4824-8adb-853e90c34c90", {
        "Lore": "d21368ac-c776-465c-9dcf-6123dd52734f",
        "Valour": "2b46330d-0ada-4eb5-a131-3d250a41ca6a",
        "Swords": "c4bd5252-d68a-4330-9431-5e8ab24c5f29",
        "Glamour": "a06241d2-c432-472c-8c7d-84228d530cfa",
    }),
    "Cleric": ("114e7aee-d1d4-4371-8d90-8a2080592faf", {
        "Knowledge": "ebe18794-b5e1-41c4-befa-4b9d6922b0ec",
        "Life": "4b5da2f5-b999-4623-8bff-a63df5560fb3",
        "Light": "c54d7591-b305-4f22-b2a7-1bf5c4a3470a",
        "Nature": "6dec76d0-df22-411c-8a78-3d6fb843ae50",
        "Tempest": "89bacf1b-8f15-4972-ada7-bf59c7c78441",
        "Trickery": "f013d01b-3310-43f7-81bf-a51130442b5e",
        "War": "b9ccf90e-b35b-4b73-b896-8ed2d32ae8c6",
        "Death": "b927a22a-d64b-48d6-bc7c-38c5f7f6a061",
    }),
    "Druid": ("457d0a6e-9da8-4f95-a225-18382f0e94b5", {
        "Land": "7458da78-34b7-4150-a42f-37197ab04510",
        "Moon": "3eab0689-e51b-4634-a690-0375d3cb2716",
        "Spores": "4b61af6c-4a44-436e-aa0a-0d11a2d6b8ee",
        "Stars": "fe416267-36f0-4346-90fc-4aeb7f25ec07",
    }),
    "Fighter": ("721dfac3-92d4-41f5-b773-b7072a86232f", {
        "Battle Master": "e668c6f1-5149-4b10-ab7e-3637ed444066",
        "Champion": "0a01dc6b-ab1a-4c0e-8a5e-4787fe1f2caf",
        "Eldritch Knight": "b722614a-303f-411a-bb19-a1882ad1f4cc",
        "Arcane Archer": "1be5aa5a-e221-4f0e-a1bf-be25f5d23224",
    }),
    "Monk": ("c4598bdb-fc07-40dd-a62c-90cc138bd76f", {
        "Open Hand": "2a5e3097-384c-4d29-8d6e-054fdfd26b80",
        "Shadow": "bf46d73f-d406-4cb8-9a1d-e6e758ca02c7",
        "Four Elements": "22894c32-54cf-49ea-b366-44bfcf01bb2a",
        "Drunken Master": "d8d9e1e3-cbd6-4240-ab1e-bd3626cb5532",
    }),
    # Oathbreaker left out on purpose: it's the broken-oath respec target,
    # not a starting oath.
    "Paladin": ("ff4d9497-023c-434a-bd14-82fc367e991c", {
        "Ancients": "b36d247e-d39f-4ae9-9476-3ec315c55789",
        "Devotion": "1c761ad0-6f5f-409e-ac1d-ddf6f85c1fc4",
        "Vengeance": "3cc3d397-c47d-4966-87ae-88827f73f645",
        "Crown": "eaad98ec-026b-429e-aa24-8274dfd1ecb7",
    }),
    "Ranger": ("36be18ba-23db-4dff-bfa6-ae105ce43144", {
        "Hunter": "0aa1cff9-c45f-4d00-a95b-99a7aa96dd06",
        "Beast Master": "6fd9547d-cc28-400e-bfa9-3a85baa70f24",
        "Gloom Stalker": "d5f10e55-84e3-409b-aa64-2098c9550319",
        "Swarmkeeper": "29dc22b5-5e22-46d8-99f9-02e348f0b0b2",
    }),
    "Rogue": ("e8b1eab0-ef11-40a2-8a0b-cee8d062bf2a", {
        "Thief": "32c7b8df-a6ec-4848-a9db-c0dce781beb9",
        "Arcane Trickster": "ede4778e-7602-440f-9075-b4bc8dc31cea",
        "Assassin": "b53a8061-f31d-4985-adfe-d4d691a918d9",
        "Swashbuckler": "f87d7b0e-bc56-4f22-b347-9ef63bfa5220",
    }),
    "Sorcerer": ("784001e2-c96d-4153-beb6-2adbef5abc92", {
        "Wild Magic": "14374d37-a70e-41a8-9dc5-85a23f8b5dd2",
        "Draconic Bloodline": "36286b0a-26f9-4b4e-9311-fd1404301d20",
        "Storm Sorcery": "d379fdae-b401-4731-8d50-277c73919ae3",
        "Shadow Magic": "b443a7fa-b36a-4cbc-9e4b-f3167de34d1b",
    }),
    "Warlock": ("b4225a4b-4bbe-4d97-9e3c-4719dbd1487c", {
        "Archfey": "733ddf8c-9ec4-4c5a-85e3-c70fd3df3c24",
        "Fiend": "8866db28-7dda-4fd6-93ed-20eca16314f0",
        "Great Old One": "e1e4a21f-9405-46ec-81a0-ccc8d58d9736",
        "Hexblade": "8fb57960-eb92-48f5-b99d-ab36519e4d4f",
    }),
    "Wizard": ("a865965f-501b-46e9-9eaa-7748e8c04d09", {
        "Abjuration": "e6a0eb75-7a01-4f40-8563-24ba2615e99b",
        "Conjuration": "7a3feb8d-dda7-46ec-9029-1f302f537432",
        "Divination": "7577b0e1-a517-4f82-8f72-05a227dc5e88",
        "Enchantment": "46d31950-6917-444e-ac87-706702825215",
        "Evocation": "c059dca1-c17d-4dce-8260-83ede5070eac",
        "Illusion": "436c9e1a-3a39-48dd-b753-7cee1bd19c00",
        "Necromancy": "fbb8347b-20e3-4846-ba91-0552cd12fc5f",
        "Transmutation": "a12f2924-30b4-4185-9db9-2c5b383ff449",
        "Bladesinging": "8047cf29-2c79-4f12-a4bf-d965a023be63",
    }),
}


def roll(random: Random) -> dict[str, dict[str, Any]]:
    # Outfits are a derangement: everyone wears someone else's clothes.
    donors = list(COMPANIONS)
    while any(a == b for a, b in zip(COMPANIONS, donors)):
        random.shuffle(donors)

    result: dict[str, dict[str, Any]] = {}
    for name, donor in zip(COMPANIONS, donors):
        class_name = random.choice(sorted(CLASSES))
        class_uuid, subclasses = CLASSES[class_name]
        subclass_name = random.choice(sorted(subclasses))
        result[name] = {
            "outfit": donor,
            "class": class_name,
            "subclass": subclass_name,
            "class_uuid": class_uuid,
            "subclass_uuid": subclasses[subclass_name],
        }
    return result
