"""User-configurable values for iTerm2 Discord Rich Presence."""

# Your Discord Application ID from https://discord.com/developers/applications
CLIENT_ID = "1474082120723857480"

# How long iTerm2 can stay in the background before presence is cleared.
BACKGROUND_TIMEOUT_SECS = 600  # 10 minutes

# How often the status message rotates while presence is active.
STATUS_ROTATE_SECS = 300  # 5 minutes

# Pool of status messages displayed under your Discord activity.
# A random one is picked on launch, on refocus, and every STATUS_ROTATE_SECS.
STATUS_MESSAGES = [
    "Crafting: documentation",
    "Slaying a legacy monolith",
    "Clearing the technical debt dungeon",
    "Boss fight: Merge conflict",
    "Farming semi-colons",
    "Casting: git push --force",
    "Tanking the pull request comments",
    "Aggroing the compiler",
    "Hunting for memory leaks",
    "Exploring the kernel space",
    "Looting the stack trace",
    "Navigating the callback hell",
    "Min-maxing the build script",
    "Searching for the missing bracket",
    "Crafting a regex string",
    "Diving into the binary sea",
    "Traveling through the PATH",
    "Resting at a breakpoint",
    "Scouting the source code",
    "Escort Mission: production release",
    "Leveling up my bash skills",
    "Casting a shell script",
    "Enchanting the config file",
    "Brewing a batch script",
    "Equipping a new framework",
    "Parsing the mana pool",
    "Summoning a child process",
    "Channeling: Async await",
    "Upgrading the compiler version",
    "Transmuting code into bugs",
    "Stuck in a logic trap",
    "OOM Error! Out of Mana",
]
