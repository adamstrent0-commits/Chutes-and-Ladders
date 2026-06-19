import discord
from discord.ext import commands
from PIL import Image, ImageDraw
import random
import os
import json

BOARD_CHANNEL_ID = 1515903999944163429
BOT_CHANNEL_ID = 1515850686066331698

SAVE_FILE = "teams.json"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

teams = {}
board_message_id = None
teams_locked = False

TEAM_COLORS = {
    "red": "🔴",
    "blue": "🔵",
    "green": "🟢",
    "yellow": "🟡",
    "purple": "🟣",
    "orange": "🟠"
}

DOT_COLORS = {
    "🔴": "red",
    "🔵": "blue",
    "🟢": "green",
    "🟡": "yellow",
    "🟣": "purple",
    "🟠": "orange"
}

ladders = {
    9: 15,
    18: 23,
    28: 33
}

chutes = {
    6: 3,
    16: 10,
    20: 14,
    29: 12
}

WIN_TILE = 33

TILE_TASKS = {
    1: "Brutus Drop: Mooleta, Bottomless Milk Bucket, Cow Slippers, Beef",
    2: "15 Easy Caskets",
    3: "Broken Zombie Axe",
    4: "Barrows Chest: Dharok’s Greataxe, Karil’s Crossbow, Ahrim’s Robetop",
    5: "Tempoross: Fish Barrel, Tome of Water, Big Harpoonfish",
    6: "Chute",
    7: "Dragon Boots",
    8: "Dragon Defender",
    9: "Ladder",
    10: "The Hueycoatl: Dragon Hunter Wand, Hueycoatl Hide, Tome of Earth, Huberte",
    11: "Zenyte Shard",
    12: "10 Hard Caskets",
    13: "Vorkath Drop: Skeletal Visage, Dragonbone Necklace, Jar of Decay",
    14: "Dagannoth Kings: Berserker Ring, Seers Ring, Archers Ring",
    15: "Kraken Tentacle",
    16: "Chute",
    17: "Dragon Warhammer",
    18: "Ladder",
    19: "Bandos Drop: Bandos Chestplate, Bandos Tassets, Bandos Hilt",
    20: "Chute",
    21: "Zulrah Drop: Tanzanite Fang, Magic Fang, Serpentine Visage",
    22: "Fire Cape",
    23: "Blood Shard",
    24: "Phantom Muspah Drop: Venator Shard, Ancient Icon",
    25: "The Gauntlet: Crystal Armour Seed, Enhanced Crystal Weapon Seed",
    26: "Ladder",
    27: "10 Master Caskets",
    28: "Cerberus Drop: Primordial Crystal, Pegasian Crystal, Eternal Crystal",
    29: "Chute",
    30: "Araxxor Drop: Araxyte Fang, Noxious Point, Noxious Blade, Noxious Pommel",
    31: "Occult Necklace",
    32: "5 Elite Caskets",
    33: "Purple Raid Chest"
}

TILE_VERSES = {
    1: "Luke 2:11",
    2: "Luke 2:15",
    3: "Matthew 2:11",
    4: "Matthew 2:13",
    5: "Matthew 2:23",
    6: "Luke 2:40",
    7: "Luke 2:46",
    8: "Mark 6:3",
    9: "Luke 2:51",
    10: "Mark 6:3",
    11: "Ephesians 4:32",
    12: "Luke 2:52",
    13: "Luke 2:52",
    14: "Matthew 3:3",
    15: "Matthew 3:16",
    16: "Matthew 7:28",
    17: "Matthew 4:19",
    18: "John 2:11",
    19: "Matthew 5:2",
    20: "Mark 4:39",
    21: "Matthew 4:24",
    22: "Matthew 14:19",
    23: "Matthew 14:25",
    24: "Matthew 16:16",
    25: "Matthew 17:2",
    26: "John 11:43",
    27: "Matthew 21:9",
    28: "Matthew 21:13",
    29: "Luke 22:19",
    30: "Luke 22:42",
    31: "Matthew 26:50",
    32: "John 19:30",
    33: "Matthew 28:6",
}

TILE_COORDS = {
    1: (755, 1085), 2: (585, 1085), 3: (410, 1085),
    4: (1050, 900), 5: (875, 900), 6: (700, 900), 7: (525, 900), 8: (355, 900), 9: (180, 900),
    10: (1050, 720), 11: (875, 720), 12: (700, 720), 13: (525, 720), 14: (355, 720), 15: (180, 720),
    16: (1050, 530), 17: (875, 530), 18: (700, 530), 19: (525, 530), 20: (355, 530), 21: (180, 530),
    22: (1050, 345), 23: (875, 345), 24: (700, 345), 25: (525, 345), 26: (355, 345), 27: (180, 345),
    28: (1050, 160), 29: (875, 160), 30: (700, 160), 31: (525, 160), 32: (355, 160), 33: (180, 160)
}


def save_game():
    data = {
        "teams": teams,
        "teams_locked": teams_locked,
        "board_message_id": board_message_id
    }

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)


def load_game():
    global teams, teams_locked, board_message_id

    try:
        with open(SAVE_FILE, "r") as f:
            data = json.load(f)

        teams = data.get("teams", {})
        teams_locked = data.get("teams_locked", False)
        board_message_id = data.get("board_message_id", None)

    except FileNotFoundError:
        teams = {}
        teams_locked = False
        board_message_id = None


def get_user_team(user_id):
    for team_name, team in teams.items():
        if user_id in team["players"]:
            return team_name, team
    return None, None


def make_board_image():
    img = Image.open("Board.png").convert("RGBA")
    draw = ImageDraw.Draw(img)

    tile_offsets = {}

    for index, (name, team) in enumerate(teams.items(), start=1):
        tile = team["tile"]
        x, y = TILE_COORDS[tile]

        count = tile_offsets.get(tile, 0)
        tile_offsets[tile] = count + 1

        x += count * 35
        y += count * 35

        dot_color = DOT_COLORS.get(team["color"], "white")

        draw.ellipse(
            (x - 28, y - 28, x + 28, y + 28),
            fill=dot_color,
            outline="black",
            width=5
        )

        draw.text((x - 8, y - 12), str(index), fill="white")

    img.save("current_board.png")

def board_text():
    msg = "Current Board:\n\n"

    for index, (name, team) in enumerate(teams.items(), start=1):
        tile = team["tile"]
        task = TILE_TASKS.get(tile, "Unknown Task")

        msg += (
            f"{index}. {team['color']} {name} Team\n"
            f"   Tile {tile} | Rollbacks: {team['rollbacks']}\n"
            f"   Task: {task}\n\n"
        )

    return msg

async def post_board_update():
    global board_message_id

    if not teams:
        return

    make_board_image()

    channel = bot.get_channel(BOARD_CHANNEL_ID)

    if channel is None:
        print("Board channel not found.")
        return

    file = discord.File(
        "current_board.png",
        filename="current_board.png"
    )

    if board_message_id is None:
        message = await channel.send(board_text(), file=file)
        board_message_id = message.id
        save_game()
    else:
        try:
            message = await channel.fetch_message(board_message_id)
            await message.edit(content=board_text(), attachments=[file])
        except Exception as e:
            print(f"Board update failed: {e}")
            message = await channel.send(board_text(), file=file)
            board_message_id = message.id
            save_game()
            
async def check_channel(interaction):
    if interaction.channel.id != BOT_CHANNEL_ID:
        await interaction.response.send_message(
            "Please use bot commands in the designated bot channel.",
            ephemeral=True
        )
        return False

    return True


@bot.event
async def on_ready():
    load_game()
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")
    print("Slash commands synced.")


@bot.tree.command(name="team_create", description="Create a team")
async def team_create(interaction: discord.Interaction, team_name: str, color: str):

    if not await check_channel(interaction):
        return

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("Staff only.", ephemeral=True)
        return

    color = color.lower()

    if color not in TEAM_COLORS:
        await interaction.response.send_message(
            "Use red, blue, green, yellow, purple, or orange.",
            ephemeral=True
        )
        return

    for name in teams:
        if name.lower() == team_name.lower():
            await interaction.response.send_message(
                "That team already exists.",
                ephemeral=True
            )
            return

    teams[team_name] = {
        "color": TEAM_COLORS[color],
        "tile": 1,
        "previous": 1,
        "rollbacks": 2,
        "players": [],
        "submitted": False
    }

    save_game()

    await interaction.response.send_message(
        f"{TEAM_COLORS[color]} {team_name} Team created."
    )

    await post_board_update()


@bot.tree.command(name="team_join", description="Join a team")
async def team_join(interaction: discord.Interaction, team_name: str):

    if not await check_channel(interaction):
        return

    if teams_locked:
        await interaction.response.send_message(
            "Teams are locked. Contact staff if you need help.",
            ephemeral=True
        )
        return

    existing_team_name, existing_team = get_user_team(interaction.user.id)

    if existing_team is not None:
        await interaction.response.send_message(
            f"You are already on {existing_team_name} Team.",
            ephemeral=True
        )
        return

    matched_team = None

    for name in teams:
        if name.lower() == team_name.lower():
            matched_team = name
            break

    if matched_team is None:
        await interaction.response.send_message(
            "That team does not exist.",
            ephemeral=True
        )
        return

    teams[matched_team]["players"].append(interaction.user.id)
    save_game()

    tile = teams[matched_team]["tile"]
    task = TILE_TASKS.get(tile, "No task listed.")
    verse = TILE_VERSES.get(tile, "No verse listed.")

    await interaction.response.send_message(
        f"{interaction.user.mention} joined {matched_team} Team.\n\n"
        f"Starting Tile: {tile}\n"
        f"Task: {task}\n"
        f"Verse: {verse}"
    )


@bot.tree.command(name="roll", description="Roll the dice")
async def roll(interaction: discord.Interaction):

    if not await check_channel(interaction):
        return

    team_name, team = get_user_team(interaction.user.id)

    if team is None:
        await interaction.response.send_message(
            "Use /team_join first.",
            ephemeral=True
        )
        return

    if not team.get("submitted", False):
        await interaction.response.send_message(
            "You must use /submit with proof before rolling.",
            ephemeral=True
        )
        return

    dice = random.randint(1, 6)
    old_tile = team["tile"]
    rolled_tile = old_tile + dice

    if rolled_tile > WIN_TILE:
        await interaction.response.send_message(
            f"{team['color']} {team_name} Team rolled {dice}.\n"
            f"Need exact roll to win. Stay on tile {old_tile}."
        )
        return

    team["previous"] = old_tile
    final_tile = rolled_tile

    msg = (
        f"{team['color']} {team_name} Team rolled {dice}.\n"
        f"Tile {old_tile} → {rolled_tile}"
    )

    if rolled_tile in ladders:
        final_tile = ladders[rolled_tile]
        msg += f"\n🪜 Ladder! {rolled_tile} → {final_tile}"

    elif rolled_tile in chutes:
        final_tile = chutes[rolled_tile]
        msg += f"\n🛝 Chute! {rolled_tile} → {final_tile}"

    task = TILE_TASKS.get(final_tile, "No task listed.")
    verse = TILE_VERSES.get(final_tile, "No verse listed.")

    msg += (
        f"\nTask: {task}\n"
        f"Verse: {verse}"
    )

    team["tile"] = final_tile
    team["submitted"] = False
    save_game()

    if final_tile == WIN_TILE:
        msg += f"\n🏆 {team['color']} {team_name} Team wins!"

    await interaction.response.send_message(msg)
    await post_board_update()


@bot.tree.command(name="rollback", description="Use one team rollback")
async def rollback(interaction: discord.Interaction):

    if not await check_channel(interaction):
        return

    team_name, team = get_user_team(interaction.user.id)

    if team is None:
        await interaction.response.send_message("You are not on a team.", ephemeral=True)
        return

    if team["rollbacks"] <= 0:
        await interaction.response.send_message("Your team has no rollbacks left.", ephemeral=True)
        return

    old_tile = team["tile"]
    team["tile"] = team["previous"]
    team["rollbacks"] -= 1
    team["submitted"] = False
    save_game()

    await interaction.response.send_message(
        f"{team['color']} {team_name} Team used a rollback.\n"
        f"Moved from tile {old_tile} back to tile {team['tile']}.\n"
        f"Rollbacks left: {team['rollbacks']}"
    )

    await post_board_update()


@bot.tree.command(name="board", description="Post the current board")
async def board(interaction: discord.Interaction):

    if not await check_channel(interaction):
        return

    if not teams:
        await interaction.response.send_message("No teams yet.")
        return

    await interaction.response.send_message("Board updated.")
    await post_board_update()


@bot.tree.command(name="override", description="Staff move a team")
async def override(interaction: discord.Interaction, team_name: str, tile: int, reason: str):

    if not await check_channel(interaction):
        return

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("Staff only.", ephemeral=True)
        return

    matched_team = None

    for name in teams:
        if name.lower() == team_name.lower():
            matched_team = name
            break

    if matched_team is None:
        await interaction.response.send_message("Team not found.", ephemeral=True)
        return

    if tile < 1 or tile > WIN_TILE:
        await interaction.response.send_message("Tile must be between 1 and 33.", ephemeral=True)
        return

    teams[matched_team]["previous"] = teams[matched_team]["tile"]
    teams[matched_team]["tile"] = tile
    teams[matched_team]["submitted"] = False
    save_game()

    await interaction.response.send_message(
        f"Staff override used.\n"
        f"{teams[matched_team]['color']} {matched_team} Team moved to tile {tile}.\n"
        f"Reason: {reason}"
    )

    await post_board_update()


@bot.tree.command(name="current_tile", description="Check what tile your team is on")
async def current_tile(interaction: discord.Interaction):

    if not await check_channel(interaction):
        return

    team_name, team = get_user_team(interaction.user.id)

    if team is None:
        await interaction.response.send_message("You are not on a team.", ephemeral=True)
        return

    tile = team["tile"]

    await interaction.response.send_message(
        f"{team['color']} {team_name} Team\n"
        f"Tile: {tile}\n"
        f"Task: {TILE_TASKS.get(tile, 'No task listed.')}\n"
        f"Verse: {TILE_VERSES.get(tile, 'No verse listed.')}\n"
        f"Rollbacks Left: {team['rollbacks']}"
    )


@bot.tree.command(name="reset", description="Reset the game")
async def reset(interaction: discord.Interaction):
    global board_message_id, teams_locked

    if not await check_channel(interaction):
        return

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("Staff only.", ephemeral=True)
        return

    teams.clear()
    board_message_id = None
    teams_locked = False
    save_game()

    await interaction.response.send_message("Game reset.")


@bot.tree.command(name="verse", description="Shows the Bible verse for a board tile")
async def verse(interaction: discord.Interaction, tile: int):

    if not await check_channel(interaction):
        return

    if tile not in TILE_VERSES:
        await interaction.response.send_message(
            "Pick a tile from 1 to 33.",
            ephemeral=True
        )
        return

    await interaction.response.send_message(
        f"Tile {tile}\nBible Verse: {TILE_VERSES[tile]}"
    )


@bot.tree.command(name="team_kick", description="Remove a player from a team")
async def team_kick(interaction: discord.Interaction, member: discord.Member):

    if not await check_channel(interaction):
        return

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message(
            "Staff only.",
            ephemeral=True
        )
        return

    team_name, team = get_user_team(member.id)

    if team is None:
        await interaction.response.send_message(
            f"{member.mention} is not on a team.",
            ephemeral=True
        )
        return

    team["players"].remove(member.id)
    save_game()

    await interaction.response.send_message(
        f"{member.mention} has been removed from {team_name} Team."
    )

    await post_board_update()


@bot.tree.command(name="lock_teams", description="Lock team joining")
async def lock_teams(interaction: discord.Interaction):
    global teams_locked

    if not await check_channel(interaction):
        return

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("Staff only.", ephemeral=True)
        return

    teams_locked = True
    save_game()

    await interaction.response.send_message("Teams are now locked. No new players can join.")


@bot.tree.command(name="submit", description="Submit proof for your current tile")
async def submit(
    interaction: discord.Interaction,
    image1: discord.Attachment,
    image2: discord.Attachment = None,
    image3: discord.Attachment = None,
    image4: discord.Attachment = None
):

    if not await check_channel(interaction):
        return

    team_name, team = get_user_team(interaction.user.id)

    if team is None:
        await interaction.response.send_message(
            "Use /team_join first.",
            ephemeral=True
        )
        return

    tile = team["tile"]
    task = TILE_TASKS.get(tile, "No task listed.")
    verse = TILE_VERSES.get(tile, "No verse listed.")

    team["submitted"] = True
    save_game()

    files = [image1]

    if image2:
        files.append(image2)

    if image3:
        files.append(image3)

    if image4:
        files.append(image4)

    await interaction.response.send_message(
        f"📸 Proof submitted by {interaction.user.mention}\n"
        f"{team['color']} {team_name} Team\n"
        f"Tile: {tile}\n"
        f"Task: {task}\n"
        f"Verse: {verse}",
        files=[await img.to_file() for img in files]
    )


@bot.tree.command(name="force_join", description="Staff add a player to a team")
async def force_join(interaction: discord.Interaction, member: discord.Member, team_name: str):

    if not await check_channel(interaction):
        return

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message(
            "Staff only.",
            ephemeral=True
        )
        return

    existing_team_name, existing_team = get_user_team(member.id)

    if existing_team is not None:
        await interaction.response.send_message(
            f"{member.mention} is already on {existing_team_name} Team.",
            ephemeral=True
        )
        return

    matched_team = None

    for name in teams:
        if name.lower() == team_name.lower():
            matched_team = name
            break

    if matched_team is None:
        await interaction.response.send_message(
            "Team not found.",
            ephemeral=True
        )
        return

    teams[matched_team]["players"].append(member.id)
    save_game()

    await interaction.response.send_message(
        f"{member.mention} was added to {matched_team} Team."
    )

import os

bot.run(os.getenv("DISCORD_TOKEN"))
