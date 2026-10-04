import json
import os
from collections.abc import Mapping
from typing import Any, ClassVar

# Imports of base Archipelago modules must be absolute.
from BaseClasses import CollectionState
from Options import OptionError
from worlds.AutoWorld import World

# Imports of your world's files must be relative.
from . import companions, items, locations, options, regions, rules, web_world, settings


# The world class is the heart and soul of an apworld implementation.
# It holds all the data and functions required to build the world and submit it to the multiworld generator.
# You could have all your world code in just this one class, but for readability and better structure,
# it is common to split up world functionality into multiple files.
# This implementation in particular has the following additional files, each covering one topic:
# regions.py, locations.py, rules.py, items.py, options.py and web_world.py.
# It is recommended that you read these in that specific order, then come back to the world class.
class BG3World(World):
    """
    Baldur's Gate 3 is a large adventure game modeled after Dungeons and Dragons 5th edition.
    """
    # The docstring should contain a description of the game, to be displayed on the WebHost.

    # You must override the "game" field to say the name of the game.
    game = "Baldur's Gate 3"

    # The WebWorld is a definition class that governs how this world will be displayed on the website.
    web = web_world.BG3WebWorld()

    # This is how we associate the options defined in our options.py with our world.
    options_dataclass = options.BG3Options
    options: options.BG3Options  # Common mistake: This has to be a colon (:), not an equals sign (=).

    settings: ClassVar[settings.BG3Settings]

    # Universal Tracker integration. UT reads this dict to wire up its map
    # tab. We use an external-pack layout (the actual pack zip lives on
    # disk outside the apworld, path supplied via the ut_pack_path
    # setting). Section names in the pack match AP location names
    # exactly, so no `poptracker_name_mapping` is needed.
    tracker_world: ClassVar = {
        "external_pack_key": "ut_pack_path",
        "map_page_maps": "maps/maps.json",
        "map_page_locations": "locations/locations.json",
    }

    # Tell UT this world can re-generate from slot_data alone, without the
    # player's YAML on disk. Requires fill_slot_data to carry every
    # generation-affecting option (see _UT_GEN_OPTION_KEYS below),
    # interpret_slot_data to signal the re-gen path, and generate_early
    # to read the passthrough back into self.options before the rest of
    # generation runs.
    ut_can_gen_without_yaml = True

    # Names of options that affect generation (location creation, item
    # pool composition, rule fan-out). Sent in slot_data so UT can
    # rebuild the world from the server without needing the original
    # YAML, and re-applied in generate_early during the UT re-gen pass.
    # Keep in sync with the option reads in items.py / locations.py.
    _UT_GEN_OPTION_KEYS: ClassVar = (
        "goal", "sync_method", "user_defined_fights", "deathlink", "deathlink_consequence",
        "killsanity", "killsanity_strictness", "questsanity", "containersanity",
        "statsanity", "statsanity_boost_by", "characters_in_logic",
        "add_act1a_treasure", "add_act1b_treasure",
        "add_act2_treasure", "add_act3_treasure",
        "trim_treasure_method", "additional_level_ups",
        "traps_percentage", "enabled_traps", "block_entrances",
        "local_fill_percent",
    )

    # Our world class must have a static location_name_to_id and item_name_to_id defined.
    # We define these in regions.py and items.py respectively, so we just set them here.
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_to_id = items.ITEM_NAME_TO_ID

    # There is always one region that the generator starts from & assumes you can always go back to.
    # This defaults to "Menu", but you can change it by overriding origin_region_name.
    origin_region_name = "Tutorial"

    # Filler held out of the multiworld pool by the local_fill_percent option and placed
    # in our own world during pre_fill. Populated by items.create_all_items; the class-level
    # default keeps pre_fill safe if create_items never ran (e.g. some tracker paths).
    local_filler: list[items.BG3Item] = []

    # Companion shuffle roll (see companions.py), made on first use so it
    # draws from self.random after fill and leaves item placement untouched.
    _companion_shuffle: dict[str, dict[str, Any]] | None = None

    def get_companion_shuffle(self) -> dict[str, dict[str, Any]]:
        # Both halves are always rolled, then the disabled one is dropped, so
        # turning one option off doesn't reroll the other. Empty when both are off.
        if self._companion_shuffle is None:
            classes = bool(self.options.randomize_companion_classes)
            clothes = bool(self.options.randomize_companion_clothes)
            shuffle = {}
            if classes or clothes:
                for name, roll in companions.roll(self.random).items():
                    shuffle[name] = {k: v for k, v in roll.items()
                                     if (k == "outfit" and clothes) or (k != "outfit" and classes)}
            self._companion_shuffle = shuffle
        return self._companion_shuffle

    def generate_early(self) -> None:
        # UT re-gen passthrough: restore options recorded in slot_data.
        re_gen = getattr(self.multiworld, "re_gen_passthrough", None)
        if re_gen and self.game in re_gen:
            slot_data = re_gen[self.game]
            for key in self._UT_GEN_OPTION_KEYS:
                if key not in slot_data:
                    continue
                opt = getattr(self.options, key, None)
                if opt is None:
                    continue
                setattr(self.options, key, opt.from_any(slot_data[key]))
            if "death_link" in slot_data:
                self.options.deathlink = self.options.deathlink.from_any(
                    slot_data["death_link"]
                )

        self.validate_user_defined_fights()

        if self.options.block_entrances == 1:
            self.multiworld.early_items[self.player]["Nautiloid Control Panel"] = 1

    @staticmethod
    def interpret_slot_data(slot_data: Mapping[str, Any]) -> Mapping[str, Any]:
        # Returning the dict (rather than mutating `self`) tells UT to
        # do a re-generation pass with `re_gen_passthrough` populated.
        # `generate_early` then loads the recorded options. See
        # UniversalTracker/worlds/tracker/docs/apworld-integration.md
        # "Generating without a YAML".
        return slot_data

    FIGHT_ACTS = {
        "Auntie Ethel": 1,
        "Spider Queen": 1,
        "Spectator": 1,
        "Bulette": 1,
        "Nere": 1,
        "Grym": 1,
        "Ch'r'ai W'wargaz": 1,
        "Shambling Mound": 2,
        "Cursed Kuo-Toa Chief": 2,
        "Malus Thorm": 2,
        "Gerringothe Thorm": 2,
        "Thisobald Thorm": 2,
        "Ch'r'ai Tska'an": 2,
        "Yurgir": 2,
        "Balthazar": 2,
        "Myrkul": 2,
        "Netherbrain": 3,
    }
    def validate_user_defined_fights(self) -> None:
        if self.options.goal == self.options.goal.option_act1_user_defined_fights:
            for fight in self.options.user_defined_fights:
                if fight not in self.FIGHT_ACTS or self.FIGHT_ACTS[fight] > 1:
                    raise OptionError(f"Invalid user-defined fight for Act 1: {fight}")
        elif self.options.goal == self.options.goal.option_act2_user_defined_fights:
            for fight in self.options.user_defined_fights:
                if fight not in self.FIGHT_ACTS or self.FIGHT_ACTS[fight] > 2:
                    raise OptionError(f"Invalid user-defined fight for Act 2: {fight}")

    # Our world class must have certain functions ("steps") that get called during generation.
    # The main ones are: create_regions, set_rules, create_items.
    # For better structure and readability, we put each of these in their own file.
    def create_regions(self) -> None:
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_items(self) -> None:
        items.create_all_items(self)

    # Our world class must also have a create_item function that can create any one of our items by name at any time.
    # We also put this in a different file, the same one that create_items is in.
    def create_item(self, name: str) -> items.BG3Item:
        return items.create_item_with_correct_classification(self, name)

    # local_fill_percent placement. The items were pulled out of the pool in create_items,
    # so every one of them must land here or the pool no longer matches the location count.
    def pre_fill(self) -> None:
        if not self.local_filler:
            return

        # Reserve a couple of sphere 1 locations. Without this, a high percentage can fill
        # every early location with filler and leave normal fill nowhere to seed progression.
        sphere_one = self.multiworld.get_reachable_locations(CollectionState(self.multiworld), self.player)
        reserved = set(self.random.sample(sphere_one, min(2, len(sphere_one))))
        viable_locations = [loc for loc in self.multiworld.get_unfilled_locations(self.player)
                            if loc not in reserved
                            and loc.name not in self.options.priority_locations.value]

        if len(viable_locations) < len(self.local_filler):
            raise OptionError(
                f"BG3: not enough locations to satisfy local_fill_percent for {self.player_name}. "
                f"Needed {len(self.local_filler)}, found {len(viable_locations)}. "
                f"This is usually caused by excess plando or priority locations.")

        self.random.shuffle(viable_locations)
        for item, location in zip(self.local_filler, viable_locations):
            location.place_locked_item(item)

    # For features such as item links and panic-method start inventory, AP may ask your world to create extra filler.
    # The way it does this is by calling get_filler_item_name.
    # For this purpose, your world *must* have at least one infinitely repeatable item (usually filler).
    # You must override this function and return this infinitely repeatable item's name.
    # In our case, we defined a function called get_random_filler_item_name for this purpose in our items.py.
    def get_filler_item_name(self) -> str:
        return items.get_random_filler_item_name(self)

    # There may be data that the game client will need to modify the behavior of the game.
    # This is what slot_data exists for. Upon every client connection, the slot's slot_data is sent to the client.
    # slot_data is just a dictionary using basic types, that will be converted to json when sent to the client.
    def fill_slot_data(self) -> Mapping[str, Any]:
        # If you need access to the player's chosen options on the client side, there is a helper for that.
        slot_data = self.options.as_dict(*self._UT_GEN_OPTION_KEYS)
        slot_data["death_link"] = slot_data.pop("deathlink")
        slot_data["death_link_consequence"] = slot_data.pop("deathlink_consequence")
        # Not in _UT_GEN_OPTION_KEYS: it does not affect generation, so UT must not
        # replay it. The mod still needs it - devDebugOnly gates debug.json and the
        # containers_dump.json coordinate anchors - so it is added here directly.
        slot_data["dev_debug_on"] = bool(self.options.dev_debug_on)
        slot_data["seed_name"] = str(self.multiworld.seed_name)
        # Not a generation option either: the mod glows unopened containers while
        # this is on (ap_options.json key "container_highlight").
        slot_data["container_highlight"] = bool(self.options.container_highlight)
        # Not in _UT_GEN_OPTION_KEYS either: the mod applies these on each
        # companion's first recruit; they don't touch generation. An entry
        # missing "outfit" or "class_uuid" means that half is off.
        slot_data["randomize_companion_classes"] = bool(self.options.randomize_companion_classes)
        slot_data["randomize_companion_clothes"] = bool(self.options.randomize_companion_clothes)
        slot_data["companion_shuffle"] = self.get_companion_shuffle()
        return slot_data

    def write_spoiler(self, spoiler_handle) -> None:
        shuffle = self.get_companion_shuffle()
        if not shuffle:
            return
        spoiler_handle.write(f"\n\nCompanion shuffle ({self.player_name}):\n")
        for name, roll in shuffle.items():
            parts = []
            if "class" in roll:
                parts.append(f"{roll['class']} ({roll['subclass']})")
            if "outfit" in roll:
                parts.append(f"wearing {roll['outfit']}'s camp clothes")
            spoiler_handle.write(f"    {name}: {', '.join(parts)}\n")

    def generate_output(self, output_directory: str) -> None:
        # Emit a .apbg3 connect file next to the other seed output. The
        # Launcher routes it to the BG3 client (see the SuffixIdentifier on
        # the Component), which pre-fills the slot name from it. "server" is
        # null at generation time - the room address isn't known yet - and is
        # left for the client to ask for.
        connect_info = {
            "server": None,
            "player": self.multiworld.get_player_name(self.player),
            "seed": str(self.multiworld.seed_name),
            "game": self.game,
        }
        file_name = f"{self.multiworld.get_out_file_name_base(self.player)}.apbg3"
        with open(os.path.join(output_directory, file_name), "w") as f:
            json.dump(connect_info, f)