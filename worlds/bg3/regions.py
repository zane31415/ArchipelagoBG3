from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from BaseClasses import Region

if TYPE_CHECKING:
    from .world import BG3World

# A region is a container for locations ("checks"), which connects to other regions via "Entrance" objects.
# Many games will model their Regions after physical in-game places, but you can also have more abstract regions.
# For a location to be in logic, its containing region must be reachable.
# The Entrances connecting regions can have rules - more on that in rules.py.
# This makes regions especially useful for traversal logic ("Can the player reach this part of the map?")

# Every location must be inside a region, and you must have at least one region.
# This is why we create regions first, and then later we create the locations (in locations.py).

_STATS = ["Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"]


def _build_rule(
    world: BG3World,
    level_fragments: int = 0,
    block_items: list[str] | None = None,
    stats: int = 0,
) -> Callable | None:
    """Build an entrance access rule callable from level, block-item, and statsanity requirements.

    Args:
        level_fragments: Number of Level Fragment items required.
        block_items: Items required only when the block_entrances option is enabled.
        stats: Raw stat investment required per stat (divided by statsanity_boost_by for item count).
    Returns None when there are no conditions so the caller can skip setting a rule.
    """
    player = world.player
    checks = []

    if level_fragments:
        n = level_fragments
        checks.append(lambda state, _n=n: state.has("Level Fragment", player, _n))

    if block_items and world.options.block_entrances == 1:
        if (block_items[0] == "Blighted Village"):
            if (world.options.goal == world.options.goal.option_rescue_halsin):
                checks.append(lambda state: state.has("Blighted Village Well", player))
            else:
                checks.append(lambda state: state.has("Underdark", player))
        elif (block_items[0] == "Moonlight Towers"):
            checks.append(lambda state: state.has("Progressive Moonlight Towers", player, 1))
        elif (block_items[0] == "Moonlight Rooftop"):
            checks.append(lambda state: state.has("Progressive Moonlight Towers", player, 2))
        elif (block_items[0] == "Mindflayer"):
            checks.append(lambda state: state.has("Progressive Moonlight Towers", player, 3))
        else:
            for item in block_items:
                checks.append(lambda state, _i=item: state.has(_i, player))

    if stats:
        count = stats / world.options.statsanity_boost_by
        statsanity = world.options.statsanity
        if (statsanity == statsanity.option_tav_only_stats
                or statsanity == statsanity.option_universal_stats):
            for stat in _STATS:
                item_name = f"{stat} Stat Boost"
                checks.append(lambda state, _i=item_name, _c=count: state.has(_i, player, _c))
        elif statsanity == statsanity.option_party_slots:
            for slot in range(1, 5):
                for stat in _STATS:
                    item_name = f"Slot {slot} {stat} Stat Boost"
                    checks.append(lambda state, _i=item_name, _c=count: state.has(_i, player, _c))

    if not checks:
        return None
    return lambda state: all(c(state) for c in checks)


def _connect(source, dest, name, world: BG3World,
             level_fragments: int = 0,
             block_items: list[str] | None = None,
             stats: int = 0) -> None:
    rule = _build_rule(world, level_fragments, block_items, stats)
    if rule is not None:
        source.connect(dest, name, rule)
    else:
        source.connect(dest, name)


def create_and_connect_regions(world: BG3World) -> None:
    create_all_regions(world)
    connect_regions(world)

def create_all_regions(world: BG3World) -> None:
    # Creating a region is as simple as calling the constructor of the Region class.
    tutorial = Region("Tutorial", world.player, world.multiworld)
    beach = Region("Beach", world.player, world.multiworld)
    crypt = Region("Crypt", world.player, world.multiworld)
    grove = Region("Grove", world.player, world.multiworld)
    blighted_village = Region("Blighted Village", world.player, world.multiworld)
    underwell = Region("Underwell", world.player, world.multiworld)
    goblin_camp = Region("Goblin Camp", world.player, world.multiworld)
    inside_goblin_camp = Region("Inside Goblin Camp", world.player, world.multiworld)
    waukeen = Region("Waukeen", world.player, world.multiworld)
    zhentarim_basement = Region("Zhentarim Basement", world.player, world.multiworld)
    hag = Region("Hag", world.player, world.multiworld)
    underdark = Region("Underdark", world.player, world.multiworld)
    grymforge = Region("Grymforge", world.player, world.multiworld)
    monastery = Region("Monastery", world.player, world.multiworld)
    creche = Region("Creche", world.player, world.multiworld)

    east_act2 = Region("East Act 2", world.player, world.multiworld)
    west_act2 = Region("West Act 2", world.player, world.multiworld)
    masons_guild = Region("Reithwin's Mason's Guild", world.player, world.multiworld)
    last_light = Region("Last Light Inn", world.player, world.multiworld)
    last_light_basement = Region("Last Light Basement", world.player, world.multiworld)
    moonrise = Region("Moonrise Towers", world.player, world.multiworld)
    moonrise_rooftop = Region("Moonrise Rooftop", world.player, world.multiworld)
    shar_gauntlet = Region("Gauntlet of Shar", world.player, world.multiworld)
    mindflayer = Region("Mindflayer Colony", world.player, world.multiworld)

    astral = Region("Astral Plane", world.player, world.multiworld)
    rivington = Region("Rivington", world.player, world.multiworld)
    wyrms_crossing = Region("Wyrm's Crossing", world.player, world.multiworld)
    lower_city_east = Region("Lower City East", world.player, world.multiworld)
    lower_city_central = Region("Lower City Central", world.player, world.multiworld)
    lower_city_west = Region("Lower City West", world.player, world.multiworld)

    blushing_mermaid = Region("Blushing Mermaid", world.player, world.multiworld)
    lower_city_sewers = Region("Lower City Sewers", world.player, world.multiworld)
    ancient_lair = Region("Ancient Lair", world.player, world.multiworld)
    undercity_ruins = Region("Undercity Ruins", world.player, world.multiworld)
    elfsong_basement = Region("Elfsong Basement", world.player, world.multiworld)
    murder_tribunal = Region("Murder Tribunal", world.player, world.multiworld)
    endgame = Region("Endgame", world.player, world.multiworld)
    sorcerous_sundries = Region("Sorcerous Sundries", world.player, world.multiworld)
    house_of_hope = Region("House of Hope", world.player, world.multiworld)
    cazador = Region("Cazador", world.player, world.multiworld)
    counting_house = Region("Counting House", world.player, world.multiworld)
    steel_watch_foundry = Region("Steel Watch Foundry", world.player, world.multiworld)
    house_of_grief = Region("House of Grief", world.player, world.multiworld)
    iron_throne = Region("Iron Throne", world.player, world.multiworld)

    # Let's put all these regions in a list.
    regions = [tutorial, beach, crypt, grove, blighted_village, underwell, goblin_camp, inside_goblin_camp, waukeen, zhentarim_basement, hag, underdark, grymforge, monastery, creche, \
            east_act2, west_act2, masons_guild, last_light, last_light_basement, moonrise, moonrise_rooftop, shar_gauntlet, mindflayer, \
            astral, rivington, wyrms_crossing, lower_city_west, lower_city_central, lower_city_east, blushing_mermaid, cazador, counting_house, \
            steel_watch_foundry, house_of_hope, sorcerous_sundries, lower_city_sewers, ancient_lair, undercity_ruins, elfsong_basement, murder_tribunal, \
            house_of_grief, endgame, iron_throne]

    # We now need to add these regions to multiworld.regions so that AP knows about their existence.
    world.multiworld.regions += regions


def connect_regions(world: BG3World) -> None:
    tutorial = world.get_region("Tutorial")
    beach = world.get_region("Beach")
    crypt = world.get_region("Crypt")
    grove = world.get_region("Grove")
    blighted_village = world.get_region("Blighted Village")
    underwell = world.get_region("Underwell")
    goblin_camp = world.get_region("Goblin Camp")
    inside_goblin_camp = world.get_region("Inside Goblin Camp")
    waukeen = world.get_region("Waukeen")
    zhentarim_basement = world.get_region("Zhentarim Basement")
    hag = world.get_region("Hag")
    
    underdark = world.get_region("Underdark")
    grymforge = world.get_region("Grymforge")
    monastery = world.get_region("Monastery")
    creche = world.get_region("Creche")

    east_act2 = world.get_region("East Act 2")
    west_act2 = world.get_region("West Act 2")
    masons_guild = world.get_region("Reithwin's Mason's Guild")
    last_light = world.get_region("Last Light Inn")
    last_light_basement = world.get_region("Last Light Basement")
    moonrise = world.get_region("Moonrise Towers")
    moonrise_rooftop = world.get_region("Moonrise Rooftop")
    shar_gauntlet = world.get_region("Gauntlet of Shar")
    mindflayer = world.get_region("Mindflayer Colony")

    astral = world.get_region("Astral Plane")
    rivington = world.get_region("Rivington")
    wyrms_crossing = world.get_region("Wyrm's Crossing")
    lower_city_east = world.get_region("Lower City East")
    sorcerous_sundries = world.get_region("Sorcerous Sundries")
    elfsong_basement = world.get_region("Elfsong Basement")
    house_of_hope = world.get_region("House of Hope")
    lower_city_central = world.get_region("Lower City Central")
    blushing_mermaid = world.get_region("Blushing Mermaid")
    cazador = world.get_region("Cazador")
    counting_house = world.get_region("Counting House")
    iron_throne = world.get_region("Iron Throne")
    lower_city_west = world.get_region("Lower City West")
    steel_watch_foundry = world.get_region("Steel Watch Foundry")
    house_of_grief = world.get_region("House of Grief")
    lower_city_sewers = world.get_region("Lower City Sewers")
    undercity_ruins = world.get_region("Undercity Ruins")
    ancient_lair = world.get_region("Ancient Lair")
    murder_tribunal = world.get_region("Murder Tribunal")
    endgame = world.get_region("Endgame")

    _connect(tutorial, beach, "Tutorial to Beach", world, level_fragments=1, block_items=["Nautiloid Control Panel"]) # Level 2
    _connect(beach, crypt, "Beach to Crypt", world, block_items=["Wither's Crypt"])
    _connect(beach, grove, "Beach to Grove", world, level_fragments=3) # Level 3
    _connect(beach, blighted_village, "Beach to Blighted Village", world, level_fragments=3) # Level 3
    _connect(blighted_village, underwell, "Blighted Village to Underwell", world, level_fragments=6, block_items=["Blighted Village"]) # Level 4
    _connect(blighted_village, goblin_camp, "Blighted Village to Goblin Camp", world, level_fragments=8) # Level 4.5
    _connect(goblin_camp, inside_goblin_camp, "Goblin Camp to Inside Goblin Camp", world, level_fragments=8, block_items=["Goblin Camp"]) # Level 4.5
    _connect(blighted_village, hag, "Blighted Village to Hag", world, level_fragments=10, stats=4, block_items=["Hag's Fireplace"]) # Level 5
    _connect(blighted_village, waukeen, "Blighted Village to Waukeen", world, level_fragments=6) # Level 4
    _connect(waukeen, zhentarim_basement, "Waukeen to Zhentarim Basement", world, level_fragments=6, block_items=["Zhentarim Basement"])

    if (world.options.goal != world.options.goal.option_rescue_halsin):
        _connect(inside_goblin_camp, underdark, "Goblin Camp to Underdark", world, level_fragments=10, block_items=["Underdark"]) # Level 5
        _connect(underdark, grymforge, "Underdark to Grymforge", world, level_fragments=14, block_items=["Grymforge"]) # Level 6
        _connect(underwell, underdark, "Blighted Village to Underdark", world, level_fragments=10, block_items=["Underdark"]) # Level 5
        _connect(blighted_village, monastery, "Blighted Village to Monastery", world, level_fragments=18, block_items=["Goblin Camp", "Mountain Pass"]) # Level 7
        _connect(monastery, creche, "Monastery to Creche", world, block_items=["Creche"])

        if (world.options.goal != world.options.goal.option_kill_inquisitor_wwargaz
            and world.options.goal != world.options.goal.option_act1_user_defined_fights):
            _connect(monastery, east_act2, "Monastery to East Act 2", world, level_fragments=22, block_items=["Act 2"]) # Level 8
            _connect(grymforge, east_act2, "Grymforge to East Act 2", world, level_fragments=22, block_items=["Goblin Camp", "Act 2"]) # Level 8
            _connect(east_act2, west_act2, "East Act 2 to West Act 2", world, level_fragments=26) # Level 9
            _connect(west_act2, masons_guild, "West Act 2 to Reithwin's Mason's Guild", world, level_fragments=26, block_items=["Reithwin's Mason's Guild"]) # Level 9
            _connect(east_act2, last_light, "East Act 2 to Last Light Inn", world, level_fragments=26) # Level 9
            _connect(last_light, last_light_basement, "Last Light Inn to Last Light Basement", world, level_fragments=26, block_items=["Last Light Basement"])
            _connect(west_act2, moonrise, "West Act 2 to Moonrise Towers", world, block_items=["Moonlight Towers"])
            _connect(west_act2, shar_gauntlet, "West Act 2 to Gauntlet of Shar", world, block_items=["Underdark", "Grymforge", "Shar Trials"])
            _connect(shar_gauntlet, moonrise_rooftop, "Gauntlet of Shar to Moonrise Rooftop", world, block_items=["Moonlight Rooftop"])
            _connect(moonrise_rooftop, mindflayer, "Moonrise Rooftop to Mindflayer Colony", world, level_fragments=30, block_items=["Mindflayer"]) # Level 10

            if (world.options.goal != world.options.goal.option_kill_myrkul
                and world.options.goal != world.options.goal.option_act2_user_defined_fights):
                _connect(mindflayer, astral, "Mindflayer Colony to Astral Plane", world, level_fragments=34, block_items=["Act 3"])
                _connect(astral, rivington, "Astral Plane to Rivington", world)
                _connect(rivington, wyrms_crossing, "Rivington to Wyrm's Crossing", world)#, block_items=["Wyrm's Crossing"]) - talking to the bridge lady?
                _connect(wyrms_crossing, lower_city_east, "Wyrm's Crossing to Lower City East", world, level_fragments=38, block_items=["Lower City East"])
                _connect(lower_city_east, lower_city_sewers, "Lower City East to Lower City Sewers", world, block_items=["Lower City Sewers"])
                _connect(lower_city_east, elfsong_basement, "Lower City East to Elfsong Basement", world, block_items=["Elfsong Basement"])
                _connect(lower_city_east, sorcerous_sundries, "Lower City East to Sorcerous Sundries", world, block_items=["Sorcerous Sundries"])
                _connect(lower_city_east, house_of_hope, "Lower City East to House of Hope", world, block_items=["House of Hope"])
                _connect(lower_city_east, murder_tribunal, "Lower City East to Murder Tribunal", world, block_items=["Murder Tribunal"])
                # lower city east


                _connect(lower_city_east, lower_city_central, "Lower City East to Lower City Central", world)#, block_items=["Lower City Central"]) -- would need a line
                _connect(lower_city_central, iron_throne, "Lower City Central to Iron Throne", world)#, block_items=["Iron Throne"]) -- need to do the door for this to make sense
                _connect(lower_city_central, blushing_mermaid, "Lower City Central to Blushing Mermaid", world, block_items=["Blushing Mermaid"])
                _connect(lower_city_central, cazador, "Lower City Central to Cazador", world, block_items=["Cazador's Palace"])
                _connect(lower_city_central, counting_house, "Lower City Central to Counting House", world, block_items=["Counting House"])
                # lower city central


                _connect(lower_city_central, lower_city_west, "Lower City Central to Lower City West", world)#, block_items=["Lower City West"]) -- would need a line
                _connect(lower_city_west, steel_watch_foundry, "Lower City West to Steel Watch Foundry", world, block_items=["Steel Watch Foundry"])
                _connect(lower_city_west, house_of_grief, "Lower City West to House of Grief", world, block_items=["House of Grief"])
                # lower city west


                # lower city sewers
                _connect(lower_city_sewers, undercity_ruins, "Lower City Sewers to Undercity Ruins", world, block_items=["Murder Tribunal", "Undercity Ruins"])
                _connect(lower_city_sewers, ancient_lair, "Lower City Sewers to Ancient Lair", world, block_items=["Ancient Lair"])

                _connect(undercity_ruins, endgame, "Undercity Ruins to Endgame", world, block_items=["Endgame"])
    