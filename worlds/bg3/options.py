from dataclasses import dataclass

from Options import Choice, DefaultOnToggle, PerGameCommonOptions, Range, Toggle, OptionSet, Visibility

class Goal(Choice):
    """
    (Dev note: Progression Balancing is recommended to be 0)
    Determines what location counts as victory.
    These goals also determine how many level ups are placed in the pool-
    Rescue Halsin: Level Cap 5 - goal is to rescue Halsin and return him safely to the Grove.
    Kill Inquisitor Wwargaz: Level Cap 8 - goal is to kill Inquisitor Wwargaz in the Creche.
        The space laser does not count.
    Act 1 user defined fights: Level Cap 8 - goal is to defeat selected bosses (see UserDefinedFights).
    Kill Myrkul: Level Cap 10 - goal is to kill the Avatar of Myrkul at the end of Act 2.
    Act 2 user defined fights: Level Cap 10 - goal is to defeat selected bosses (see UserDefinedFights).
    Kill the Nether Brain: Level Cap 12 - goal is to kill the Nether Brain at the end of Act 3. UNTESTED.
    Act 3 user defined fights: Level Cap 12 - goal is to defeat selected bosses (see UserDefinedFights). UNTESTED.
    """

    display_name = "Goal"

    option_rescue_halsin = 0
    option_kill_inquisitor_wwargaz = 1
    option_act1_user_defined_fights = 2
    option_kill_myrkul = 3
    option_act2_user_defined_fights = 4
    option_kill_nether_brain = 5
    option_act3_user_defined_fights = 6

    default = option_rescue_halsin

class UserDefinedFights(OptionSet):
    """
    If using a User Defined Fights goal, select which fights are required to complete the goal.
    Act 2 fights require the act2_user_defined_fights goal to be selected.
    Act 3 fights require the act3_user_defined_fights goal to be selected.
    Act 1 fights are Auntie Ethel - Ch'r'ai W'wargaz, Act 2 fights are Shambling Mound - Myrkul, Act 3 fights are everything past Myrkul.
    """
    valid_keys = [
        "Auntie Ethel",
        "Spider Queen",
        "Spectator",
        "Bulette",
        "Nere",
        "Grym",
        "Ch'r'ai W'wargaz",
        "Shambling Mound",
        "Cursed Kuo-Toa Chief",
        "Malus Thorm",
        "Gerringothe Thorm",
        "Thisobald Thorm",
        "Ch'r'ai Tska'an",
        "Yurgir",
        "Balthazar",
        "Myrkul",
        "'Jaheira'",
        "Ch'r'ai Har'rak",
        "Lorroakan",
        "Raphael",
        "Mystic Carrion",
        "Ansur",
        "Sarevok",
        "Cazador",
        "Steel Watcher Titan",
        "Viconia",
        "Orin",
        "Gortash", 
        "Netherbrain"
    ]
    display_name = "User Defined Fights"
    default = {"Auntie Ethel",
        "Spider Queen",
        "Spectator",
        "Bulette",
        "Nere",
        "Grym",
        "Ch'r'ai W'wargaz",
        "Shambling Mound",
        "Cursed Kuo-Toa Chief",
        "Malus Thorm",
        "Gerringothe Thorm",
        "Thisobald Thorm",
        "Ch'r'ai Tska'an",
        "Yurgir",
        "Balthazar",
        "Myrkul",
        "'Jaheira'",
        "Ch'r'ai Har'rak",
        "Lorroakan",
        "Raphael",
        "Mystic Carrion",
        "Ansur",
        "Sarevok",
        "Cazador",
        "Steel Watcher Titan",
        "Viconia",
        "Orin",
        "Gortash", 
        "Netherbrain"}

class KillSanity(Choice):
    """
    Whether kills of individual creatures should be locations.
    Kills do _not_ count if they are done by falling damage or by being thrown into a chasm.
    
    Currently the only option is "All Nonmissable Hostiles" -  The intent was all monsters that are either default or story-forced hostile,
    and are not likely to be missed by advancing plot. There still do exist some fights that are technically missable (paladins, Nere, etc), but
    only by transitions that have explicit warnings on them.

    Nonmissable Hostiles Location count - Halsin: 151, Wwargaz: 282, Myrkul: 522, Netherbrain: 971
    """
    display_name = "Killsanity"
    option_off = 0
    option_all_nonmissable_hostiles = 1
    #option_include_missible = 2
    #option_nonmissable_nongood = 3
    #option_missable_nongood = 4
    #option_nonmissable_scorched_earth = 5
    #option_everything_everywhere_they_all_die = 6
    default = option_all_nonmissable_hostiles

class KillSanityStrictness(Choice):
    """
    If Killsanity is on, determines how strict the requirements are for a kill to count as a location.
    Strict: Only kills by player characters count.
    Normal: Only kills count. This is the default.
    Relaxed: As long as they die, it counts.
    """
    display_name = "Killsanity Strictness"
    option_strict = 0
    option_normal = 1
    option_relaxed = 2
    default = option_normal

class QuestSanity(Choice):
    """
    Whether quest updates should be locations.
    Some locations may be buggy or missable- please tell the BG3 channel if any quest doesn't complete that you think should've.
    Due to the nature of the branching of BG3 paths, many quests had to have choices as to what options were viable.
    Currently the only option is "Most Content" - skill checks are not expected to be passed _unless_ future content depends on it.

    Most Content Location count - Halsin: 178, Wwargaz: 281, Myrkul: 346, Netherbrain: 559
    """
    display_name = "Questsanity"
    option_off = 0
    option_most_content = 1
    #option_random_alignment = 2
    #option_progressive_count = 3
    default = option_off

class ContainerSanity(Choice):
    """
    Whether opening containers should be locations. It turns every
    openable container placed in a Prologue/Act 1-3 level into a check.
    Caveats/Disclaimers:
    Locations that require stealing are limited in Act 1, but relaxed in Act 2+3.
    Destroying a container also sends the check.
    Not all containers are locations - some are bugged or broken or inaccessible.

    Containersanity location count - Halsin: 1773, Wwargaz: 2683, Myrkul: 5245, Netherbrain: 10575
    """
    display_name = "Containersanity"
    option_off = 0
    option_no_really_dont_do_this = 1
    option_i_suppose_if_you_insist = 2
    default = option_off

class ContainerHighlight(Toggle):
    """
    Highlights containers in the world so you can find them. This is rather disruptive so is only
    recommended if you are using Containersanity. Additionally, many containers will be highlighted
    that are not actually locations - some are unreachable or bugged or whatever. The highlight
    only knows whether things "could" be locations.
    """
    display_name = "Container Highlight"
    default = False

class StatSanity(Choice):
    """
    Whether stats should be items. Currently unimplemented. If selected, all characters start at all stats at 8 and you must
    get stats from the multiworld. This is currently only in testing.
    Tav only stats: Only Tav's stats are randomized, and the companions' stats are left alone.
    Party slots: Stats are only applied to party slots, and not the characters. Rearranging the party will rearrange stats.
    Universal stats: Stats are not character specific, and all characters get the same stat boosts when a stat item is received.
    Character stats: Stats are character specific, and each character's stats are randomized separately.
    """
    visibility = Visibility.none
    display_name = "Statsanity"
    option_off = 0
    option_tav_only_stats = 1
    option_party_slots = 2
    option_universal_stats = 3
    option_character_stats = 4
    default = option_off

class StatSanityBoostBy(Range):
    """
    If Statsanity is on, determines how much each stat item boosts the stat by.
    Halsin requires stats at 12, Wwargaz requires stats at 16, Myrkul requires stats at 20.
    The number of item slots taken will be characters * 6 * (required_stat - 8) / boost_amount, 
    so for example if boost_amount is 2, goal is Myrkul, and party_slots is chosen,
    the number of items taken will be 4*6*6 = 144 (this is the highest option).
    Even numbers only, please.
    """
    visibility = Visibility.none
    display_name = "Statsanity Boost By"
    range_start = 2
    range_end = 8
    default = 2

class CharactersInLogic(OptionSet):
    """
    Which characters the generator should assume you will recruit.
    A character NOT listed here has their character-specific plot events removed from the
    location pool: locations named "<Character>: ..." and any "Recruit <Character>" location
    (e.g. removing Lae'zel drops "Lae'zel: Deal with Patrol" and "Beach-LZ: Recruit Lae'zel").
    If Questsanity is on, determines which characters' quest completions are included in logic.
    Currently in testing - not considered stable. In particular Halsin seems required through act 2.
    """
    valid_keys = ["Astarion", "Gale", "Karlach", "Lae'zel", "Shadowheart", "Wyll", "Halsin", "Minthara"]
    display_name = "Characters in Logic"
    default = {"Astarion", "Gale", "Karlach", "Lae'zel", "Shadowheart", "Wyll", "Halsin", "Minthara"}

class Deathlink(Toggle):
    """
    If true, when a player dies, all players receive an item that kills them. Currently in testing.
    """
    display_name = "Deathlink"
    default = False

class DeathlinkConsequence(Choice):
    """
    If Deathlink is on, determines what happens when a player receives a deathlink.
    Kill: The player dies immediately.
    Knockout: The player is knocked out.
    """
    display_name = "Deathlink Consequence"
    option_kill = 0
    option_knockout = 1
    default = option_kill

class AdditionalLevelFragments(Range):
    """
    For an easier play through, this adds items to support additional levels into the pool. Not recommended.
    Each level up requires 4 fragments, so if you add 40 fragments, there will be 10 additional level ups available.
    Logic does not account for these- you are still expected to be able to clear the locations at the expected levels.
    """
    display_name = "Additional Level Fragments"
    range_start = 0
    range_end = 40
    default = 0

class SyncMethod(Choice):
    """
    Determines how AP items will be delivered into BG3.
    With a current mod and client, items are delivered automatically within about a second regardless
    of this choice, and the AP Sync scroll remains as a manual "force a sync now" button.
    This option only changes behavior with an OLD mod version (no sync timer):
    Scroll_Tav - Items will only be generated when the scroll is cast, and placed in Tav's inventory.
    Any_action_Tav - Items will be generated when ANYBODY takes ANY action that the game considers worth triggering the listener flag for
        (which is most things).
    """

    display_name = "SyncMethod"
    visibility = Visibility.none

    option_scroll_tav = 0
    option_any_action_tav = 1

    default = option_any_action_tav

class TrimTreasureMethod(Choice):
    """
    The standard method of having 1:1 items:locations does not work for BG3. Each option instead lists how many locations or items they add.
    Locations are filled with progression first, then useful, and if there is room left, filler.
    If there are not enough locations for all of the useful items, they will be trimmed. This option determines how this trimming is done.
    - Remove Later Treasure First: Removes treasure items that are found later in the game first. This is the recommended option for a more balanced playthrough.
    - Remove Random Treasure: Removes treasure items at random.
    """
    display_name = "Trim Treasure Method"
    option_remove_later_treasure_first = 0
    option_remove_random_treasure = 1
    default = option_remove_later_treasure_first

class AddAct1ATreasure(Toggle):
    """
    Adds 26 items into the pool.
    """
    display_name = "Add Act 1 Overworld Treasure"
    default = True

class AddAct1BTreasure(Toggle):
    """
    Adds 62 items into the pool.
    """
    display_name = "Add Act 1 Underdark Treasure"
    default = True

class AddAct2Treasure(Toggle):
    """
    Adds 103 items into the pool.
    """
    display_name = "Add Act 2 Treasure"
    default = False

class AddAct3Treasure(Toggle):
    """
    Adds 191 items into the pool.
    """
    display_name = "Add Act 3 Treasure"
    default = False

class TrapsPercentage(Range):
    """
    What percent of filler items should be traps.
    """
    display_name = "Trap Chance"
    range_start = 0
    range_end = 100
    default = 0

class LocalFillPercent(Range):
    """
    What percent of your filler and trap items are placed in your own world instead of
    being shuffled into the multiworld.
    Useful with large location counts (containersanity especially), which would otherwise
    flood every other player's pool with BG3 lockpicks and healing potions.
    Items named in local_items or non_local_items are left alone. Does nothing in a
    single player game.
    """
    display_name = "Local Fill Percent"
    range_start = 0
    range_end = 98
    default = 0

class EnabledTraps(OptionSet):
    """
    Which kinds of traps should be enabled. Confusion traps are highly recommended to be disabled- it can make towns hostile. Save often.
    """
    valid_keys = ["Monster", "Bleeding", "Stun", "Blinded", "Confusion", "Sussur", "Clown"]
    display_name = "Enabled Trap List"
    default = {"Monster", "Bleeding", "Stun", "Blinded", "Confusion", "Sussur", "Clown"}

class BlockEntrances(Toggle):
    """
    If true, there will be barriers placed in the world that block advancement until a required item is received. This is currently in testing and may be buggy.
    """
    display_name = "Block Entrances"
    default = False

class RandomizeCompanionClasses(Toggle):
    """
    If true, each recruitable companion starts at a random class and subclass instead of their
    usual one (Lae'zel the Wizard, Karlach the Bard, ...). Applied when they are first recruited;
    only level 1 is built for you, later levels are yours to pick. Your own character is never
    changed.
    """
    display_name = "Randomize Companion Classes"
    default = False

class RandomizeCompanionClothes(DefaultOnToggle):
    """
    If true, each recruitable companion wears another companion's camp clothes, shoes and
    underwear, applied when they are first recruited. Your own character is never changed.
    """
    display_name = "Randomize Companion Clothes"
    default = False

class DevDebugOn(Toggle):
    """
    If true, logs debug items in debug.json
    """
    visibility = Visibility.none
    display_name = "DevDebugOn"
    default = False


#class FeatsAsItems(Toggle):
#    """
#    If true, no feats will be allowed to be taken on level up, and additional items will be added to the pool
#    that grant feats when received. Currently unimplemented.
#    """

#    display_name = "Feats as Items"
#    default = False


#class StatsAsItems(Toggle):
#    """
#    If true, Tav will have base 8 in all stats, and additional items will be added to the pool
#    that grant stat improvements when received. Currently unimplemented.
#    """

#    display_name = "Stats as Items"
#    default = False

#class ApprovalItems(Toggle):
#    """
#    If true, additional items will be added to the pool that will randomly increase or decrease random
#    companions' approval when received. Currently unimplemented.
#    """

#    display_name = "Approval Items"
#    default = False



# We must now define a dataclass inheriting from PerGameCommonOptions that we put all our options in.
# This is in the format "option_name_in_snake_case: OptionClassName".
@dataclass
class BG3Options(PerGameCommonOptions):
    goal: Goal
    user_defined_fights: UserDefinedFights
    killsanity: KillSanity
    killsanity_strictness: KillSanityStrictness
    questsanity: QuestSanity
    containersanity: ContainerSanity
    container_highlight: ContainerHighlight
    statsanity: StatSanity
    statsanity_boost_by: StatSanityBoostBy
    characters_in_logic: CharactersInLogic
    deathlink: Deathlink
    deathlink_consequence: DeathlinkConsequence
    sync_method: SyncMethod
    add_act1a_treasure: AddAct1ATreasure
    add_act1b_treasure: AddAct1BTreasure
    add_act2_treasure: AddAct2Treasure
    add_act3_treasure: AddAct3Treasure
    trim_treasure_method: TrimTreasureMethod
    additional_level_ups: AdditionalLevelFragments
    traps_percentage: TrapsPercentage
    local_fill_percent: LocalFillPercent
    enabled_traps: EnabledTraps
    block_entrances: BlockEntrances
    randomize_companion_classes: RandomizeCompanionClasses
    randomize_companion_clothes: RandomizeCompanionClothes
    dev_debug_on: DevDebugOn
#    objects_as_checks: ObjectsAsChecks
#    feats_as_items: FeatsAsItems
#    stats_as_items: StatsAsItems
#    approval_items: ApprovalItems

