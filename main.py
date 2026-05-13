import discord
from discord.ext import commands
import json
import os
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
TOKEN = os.getenv("DISCORD_TOKEN")   # set this as an env variable, never hardcode
PREFIX = "!"
DATA_FILE = "/app/data/ads_data.json"

CITIES = [
    "malmö",
    "helsingborg",
    "ängelholm",
    "landskrona",
    "lund",
    "linköping",
    "stockholm",
    "halmstad",
]

# ── Data helpers ──────────────────────────────────────────────────────────────
def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        city: {"active": False, "updated_by": None, "updated_at": None}
        for city in CITIES
    }

def save_data(data: dict) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def match_city(input_str: str) -> str | None:
    """Case-insensitive city lookup."""
    return next((c for c in CITIES if c == input_str.lower().strip()), None)

# ── Bot setup ─────────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user} (ID: {bot.user.id})")

# ── Commands ──────────────────────────────────────────────────────────────────

@bot.command(name="help")
async def help_cmd(ctx: commands.Context):
    city_list = ", ".join(c.title() for c in CITIES)
    embed = discord.Embed(
        title="📢 Ads Tracker — Kommandon",
        color=0x5865F2,
    )
    embed.add_field(
        name="`!ads`",
        value="Visa alla städer och deras annonskstatus.",
        inline=False,
    )
    embed.add_field(
        name="`!active <stad>`",
        value="Markera en stad som **aktiv**.\nEx: `!active Helsingborg`",
        inline=False,
    )
    embed.add_field(
        name="`!inactive <stad>`",
        value="Markera en stad som **inaktiv**.\nEx: `!inactive Malmö`",
        inline=False,
    )
    embed.add_field(name="Städer", value=city_list, inline=False)
    embed.set_footer(text="VerkstadsOffert Ads Tracker")
    await ctx.send(embed=embed)


@bot.command(name="ads")
async def ads_cmd(ctx: commands.Context):
    data = load_data()

    active_lines = []
    inactive_lines = []

    for city in CITIES:
        info = data[city]
        label = city.title()

        if info["updated_by"] and info["updated_at"]:
            meta = f"*(upd. {info['updated_at']} av {info['updated_by']})*"
        else:
            meta = "*(aldrig uppdaterad)*"

        if info["active"]:
            active_lines.append(f"🟢 **{label}** {meta}")
        else:
            inactive_lines.append(f"🔴 {label} {meta}")

    embed = discord.Embed(title="📍 Annonsstatus — Översikt", color=0x57F287)

    embed.add_field(
        name=f"Aktiva ({len(active_lines)})",
        value="\n".join(active_lines) if active_lines else "*Inga aktiva städer*",
        inline=False,
    )
    embed.add_field(
        name=f"Inaktiva ({len(inactive_lines)})",
        value="\n".join(inactive_lines) if inactive_lines else "*Alla städer är aktiva*",
        inline=False,
    )
    embed.set_footer(text=f"Hämtad: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    await ctx.send(embed=embed)


@bot.command(name="active")
async def active_cmd(ctx: commands.Context, *, city: str = None):
    if not city:
        await ctx.send("❌ Ange en stad: `!active <stad>`")
        return

    matched = match_city(city)
    if not matched:
        city_list = ", ".join(c.title() for c in CITIES)
        await ctx.send(f"❌ Okänd stad: **{city}**\nTillgängliga: {city_list}")
        return

    data = load_data()
    data[matched]["active"] = True
    data[matched]["updated_by"] = ctx.author.display_name
    data[matched]["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    save_data(data)

    await ctx.send(f"✅ **{matched.title()}** är nu **aktiv** — satt av {ctx.author.display_name}")


@bot.command(name="inactive")
async def inactive_cmd(ctx: commands.Context, *, city: str = None):
    if not city:
        await ctx.send("❌ Ange en stad: `!inactive <stad>`")
        return

    matched = match_city(city)
    if not matched:
        city_list = ", ".join(c.title() for c in CITIES)
        await ctx.send(f"❌ Okänd stad: **{city}**\nTillgängliga: {city_list}")
        return

    data = load_data()
    data[matched]["active"] = False
    data[matched]["updated_by"] = ctx.author.display_name
    data[matched]["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    save_data(data)

    await ctx.send(f"🔴 **{matched.title()}** är nu **inaktiv** — satt av {ctx.author.display_name}")


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("DISCORD_TOKEN env variable is not set!")
    bot.run(TOKEN)
