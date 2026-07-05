import logging
import sys
from pathlib import Path

from aiogram import Dispatcher, html

from keyboards import create_menu_keyboard, create_favorites_management_keyboard, pagination_keyboard, player_info_keyboard, search_again_keyboard

# Add parent directory to path to import states
sys.path.insert(0, str(Path(__file__).parent.parent))

from decor import async_log_function_call
from states import FootballerStates, PlayerSearchStates

# Get the directory of the current script
script_dir = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(filename)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(script_dir / "bot_logger.log", mode="w", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

import sys
from os import getenv
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram import Message, ReplyKeyboardMarkup, Update
from commands import *
from config import TOKEN
from commands import bot_commands, START, UPCOMING_MATCHES, STANDINGS, NEWS, FAVORITE_TEAMS, PLAYER_SEARCH
import json
from decor import *

dp = Dispatcher()

# Get the directory of the current script
script_dir = Path(__file__).parent

with open(script_dir / "footballers.json", "r", encoding="utf-8") as file:
    footballers = json.load(file)

NEWS_ITEMS = [
    "Transfer window updates and match previews.",
    "Manchester City confirms contract talks with key midfielder.",
    "Arsenal reports positive injury recovery for first-team defender.",
    "Barcelona unveils new tactical setup ahead of derby clash.",
    "Real Madrid announces squad rotation plan for packed schedule.",
    "Bayern Munich extends unbeaten run in domestic competition.",
    "Liverpool youngster earns first senior team call-up.",
    "Juventus secures late winner in dramatic away fixture.",
    "PSG manager praises team's defensive discipline in recent win.",
    "Inter Milan prepares for top-of-the-table showdown this weekend.",
    "AC Milan confirms return date for injured team captain.",
    "Chelsea focuses on set-piece improvements in training camp.",
    "Tottenham scouts shortlist new striker options for next season.",
    "Borussia Dortmund talent attracts interest from European clubs.",
    "Atletico Madrid posts strong home form statistics this month.",
    "Napoli continues title push with important clean-sheet victory.",
    "Ajax academy graduate signs long-term professional contract.",
    "Porto targets midfield reinforcements before transfer deadline.",
    "Benfica coach highlights pressing intensity after latest match.",
    "Roma confirms pre-match fitness tests for two starters.",
    "Sevilla announces youth prospects for upcoming cup tie."
]
NEWS_PAGE_SIZE = 10


def build_news_page(page: int) -> tuple[str, int, int]:
    total_pages = (len(NEWS_ITEMS) + NEWS_PAGE_SIZE - 1) // NEWS_PAGE_SIZE
    page = max(1, min(page, total_pages))

    start = (page - 1) * NEWS_PAGE_SIZE
    end = start + NEWS_PAGE_SIZE
    page_items = NEWS_ITEMS[start:end]

    lines = [f"{start + i + 1}. {item}" for i, item in enumerate(page_items)]
    text = "Latest football news:\n" + "\n".join(lines)
    return text, total_pages, page

for player in footballers:
    print(player["name"])

@dp.message(COMMAND_START)
@async_log_function_call
async def command_start_handler(message: Message) -> None:
    await message.answer(f"Hello, {html.bold(message.from_user.full_name)}!", 
                         reply_markup=create_menu_keyboard())

@async_log_function_call
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Football Info Bot!\nChoose an option:",
        reply_markup=create_menu_keyboard()
    )

@async_log_function_call
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        """
Available commands:
/start - Start the bot
/matches - Upcoming matches
/standings - League standings
/news - Football news
/favorite_teams - Show favorite teams
/footballers - List of footballers
"""
    )

@async_log_function_call
# /matches command
async def matches(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Upcoming matches:\n"
        "Arsenal vs Chelsea\n"
        "Barcelona vs Real Madrid\n"
        "Bayern vs Dortmund"
    )


@async_log_function_call
async def standings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Premier League Standings:\n"
        "1. Arsenal\n"
        "2. Manchester City\n"
        "3. Liverpool"
    )

@async_log_function_call
async def news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text, total_pages, page = build_news_page(1)
    await update.message.reply_text(
        text,
        reply_markup=pagination_keyboard(page, total_pages)
    )


@async_log_function_call
async def news_pagination_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query is None:
        return

    await query.answer()
    data = query.data or ""

    if data == "noop":
        return

    if not data.startswith("page:"):
        return

    page_str = data.split(":", 1)[1]
    if not page_str.isdigit():
        return

    text, total_pages, page = build_news_page(int(page_str))
    await query.edit_message_text(
        text=text,
        reply_markup=pagination_keyboard(page, total_pages)
    )


@async_log_function_call
async def buton_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()

    if context.user_data.get('searching'):
        await handle_search_query(update, context)
        return

    if context.user_data.get('favorite_mode'):
        await handle_favorite_input(update, context)
        return

    if text in ("Upcoming Matches", "⚽ Upcoming Matches"):
        await matches(update, context)

    elif text in ("Standings", "📊 Standings"):
        await standings(update, context)

    elif text in ("Football News", "📰 Football News"):
        await news(update, context)

    elif text in ("Favorite Teams", "❤️ Favorite Teams"):
        await favorite_teams_handler(update, context)

    elif text == "⭐ Manage Favorites":
        await favorites_management_handler(update, context)

    elif text in ("➕ Add favorite team", "➕ Add favorite player", "❌ Delete favorite team", "❌ Delete favorite player"):
        await start_favorite_management(update, context, text)

    elif text == "🔙 Back to Menu":
        context.user_data.pop('favorite_mode', None)
        await update.message.reply_text("Select an option:", reply_markup=create_menu_keyboard())

    elif text in ("➕ Add footballer", "Add footballer", "👥 Footballers"):
        await add_footballer_handler(update, context)

    elif text in ("❌ Delete footballer", "Delete footballer"):
        await delete_footballer_handler(update, context)

    elif text in ("Search Player", "🔍 Search Player"):
        await search_player_command(update, context)

    elif 'state' in context.user_data:
        # User is in the process of adding a footballer
        await handle_footballer_input(update, context)

    else:
        # Let any plain text message act as a player search query.
        results = search_players(text)
        if results:
            context.user_data['search_results'] = results
            context.user_data['current_player_index'] = 0
            await display_player_info(update, context, 0)
            return

        await update.message.reply_text(
            "❌ No players found. Try a player's name, club, or country."
        )
@async_log_function_call
async def list_footballers_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = "List of Footballers:\n"
    for player in footballers:
        message += f"- {player['name']}\n"
    await update.message.reply_text(message)
@sync_log_function_call
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("matches", matches))
    app.add_handler(CommandHandler("standings", standings))
    app.add_handler(CommandHandler("news", news))
    app.add_handler(CommandHandler("search", search_player_command))
    app.add_handler(CommandHandler("favorite_teams", buton_handler))
    app.add_handler(CallbackQueryHandler(news_pagination_callback, pattern=r"^(page:\d+|noop)$"))
    app.add_handler(CallbackQueryHandler(player_navigation_callback, pattern=r"^(player_prev:|player_next:|back_to_menu|new_search)"))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, buton_handler)
    )

    print("Bot is running...")
    app.run_polling()

@async_log_function_call
async def add_footballer_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start adding a new footballer."""
    context.user_data['state'] = 'name_state'
    context.user_data.pop('adding_footballer', None)
    await update.message.reply_text("Please enter the footballer's name:")


def save_footballer_to_json(footballer_data: dict) -> None:
    """Append a footballer to footballers.json and refresh the in-memory list."""
    global footballers
    footballers.append(footballer_data)
    with open(script_dir / "footballers.json", "w", encoding="utf-8") as file:
        json.dump(footballers, file, ensure_ascii=False, indent=4)


def delete_footballer_from_json(player_name: str) -> bool:
    """Remove a footballer from footballers.json by name and update the in-memory list."""
    global footballers
    for player in footballers:
        if player.get('name', '').lower() == player_name.strip().lower():
            footballers.remove(player)
            with open(script_dir / "footballers.json", "w", encoding="utf-8") as file:
                json.dump(footballers, file, ensure_ascii=False, indent=4)
            return True
    return False


async def delete_footballer_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ask the user for the footballer name to delete."""
    context.user_data['state'] = 'delete_footballer_name'
    await update.message.reply_text("Send the footballer's name you want to delete:")


def load_favorite_teams() -> list:
    """Read favorite teams from favorite_teams.json."""
    with open(script_dir / "favorite_teams.json", "r", encoding="utf-8") as file:
        return json.load(file)


def load_favorite_players() -> list:
    """Read favorite players from favorite_players.json."""
    with open(script_dir / "favorite_players.json", "r", encoding="utf-8") as file:
        return json.load(file)


def save_favorite_teams(teams: list) -> None:
    """Save favorite teams to favorite_teams.json."""
    with open(script_dir / "favorite_teams.json", "w", encoding="utf-8") as file:
        json.dump(teams, file, ensure_ascii=False, indent=4)


def save_favorite_players(players: list) -> None:
    """Save favorite players to favorite_players.json."""
    with open(script_dir / "favorite_players.json", "w", encoding="utf-8") as file:
        json.dump(players, file, ensure_ascii=False, indent=4)


async def favorite_teams_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show the current list of favorite teams from favorite_teams.json."""
    teams = load_favorite_teams()
    if not teams:
        await update.message.reply_text("No favorite teams yet.")
        return

    message = "⭐ Favorite Teams:\n" + "\n".join(f"- {team}" for team in teams)
    await update.message.reply_text(message)


async def favorite_players_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show the current list of favorite players from favorite_players.json."""
    players = load_favorite_players()
    if not players:
        await update.message.reply_text("No favorite players yet.")
        return

    message = "⚽ Favorite Players:\n" + "\n".join(f"- {player}" for player in players)
    await update.message.reply_text(message)


async def favorites_management_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show the favorites management keyboard."""
    await update.message.reply_text("Choose what you want to manage:", reply_markup=create_favorites_management_keyboard())


async def start_favorite_management(update: Update, context: ContextTypes.DEFAULT_TYPE, action_text: str):
    """Start adding or deleting a favorite item."""
    if action_text == "➕ Add favorite team":
        context.user_data['favorite_mode'] = 'add_team'
        await update.message.reply_text("Send the team name you want to add:")
    elif action_text == "➕ Add favorite player":
        context.user_data['favorite_mode'] = 'add_player'
        await update.message.reply_text("Send the player name you want to add:")
    elif action_text == "❌ Delete favorite team":
        context.user_data['favorite_mode'] = 'delete_team'
        await update.message.reply_text("Send the team name you want to delete:")
    elif action_text == "❌ Delete favorite player":
        context.user_data['favorite_mode'] = 'delete_player'
        await update.message.reply_text("Send the player name you want to delete:")


async def handle_favorite_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle add/delete requests for favorite teams and players."""
    value = (update.message.text or "").strip()
    if not value:
        await update.message.reply_text("Please enter a value.")
        return

    mode = context.user_data.get('favorite_mode')

    if mode == 'add_team':
        teams = load_favorite_teams()
        if value not in teams:
            teams.append(value)
            save_favorite_teams(teams)
            await update.message.reply_text(f"✅ Added favorite team: {value}")
        else:
            await update.message.reply_text(f"ℹ️ Team already in favorites: {value}")

    elif mode == 'add_player':
        players = load_favorite_players()
        if value not in players:
            players.append(value)
            save_favorite_players(players)
            await update.message.reply_text(f"✅ Added favorite player: {value}")
        else:
            await update.message.reply_text(f"ℹ️ Player already in favorites: {value}")

    elif mode == 'delete_team':
        teams = load_favorite_teams()
        if value in teams:
            teams.remove(value)
            save_favorite_teams(teams)
            await update.message.reply_text(f"✅ Removed favorite team: {value}")
        else:
            await update.message.reply_text(f"⚠️ Team not found: {value}")

    elif mode == 'delete_player':
        players = load_favorite_players()
        if value in players:
            players.remove(value)
            save_favorite_players(players)
            await update.message.reply_text(f"✅ Removed favorite player: {value}")
        else:
            await update.message.reply_text(f"⚠️ Player not found: {value}")

    context.user_data.pop('favorite_mode', None)

    if mode in {'add_team', 'delete_team'}:
        await favorite_teams_handler(update, context)
    elif mode in {'add_player', 'delete_player'}:
        await favorite_players_handler(update, context)

    await update.message.reply_text("Choose another action or go back:", reply_markup=create_favorites_management_keyboard())


def search_players(query: str) -> list:
    """Search players by name, club, or country (case-insensitive)."""
    if not query:
        return []

    query_lower = query.strip().lower()
    if not query_lower:
        return []

    variants = {query_lower}
    if query_lower.endswith("s"):
        variants.add(query_lower[:-1])

    results = []

    for player in footballers:
        player_text = " ".join([
            player['name'].lower(),
            player['club'].lower(),
            player['country'].lower(),
        ])

        if any(variant in player_text for variant in variants):
            results.append(player)

    return results


@async_log_function_call
async def search_player_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /search or Search Player button"""
    await update.message.reply_text("🔍 Enter player name, club, or country:")
    context.user_data['searching'] = True


@async_log_function_call
async def handle_search_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the user's search query"""
    if not context.user_data.get('searching'):
        return
    
    query = (update.message.text or "").strip()
    
    # First check for exact name match
    for player in footballers:
        if query.lower() == player['name'].lower():
            context.user_data['search_results'] = [player]
            context.user_data['current_player_index'] = 0
            context.user_data['searching'] = False
            await display_player_info(update, context, 0)
            return
    
    # If no exact match, search by partial name, club, or country
    results = search_players(query)
    
    if not results:
        await update.message.reply_text(
            "❌ No players found matching your search. Try another search!",
            reply_markup=search_again_keyboard()
        )
        context.user_data['searching'] = False
        return
    
    # Store results in context
    context.user_data['search_results'] = results
    context.user_data['current_player_index'] = 0
    context.user_data['searching'] = False
    
    # Display first result
    await display_player_info(update, context, 0)


@async_log_function_call
async def display_player_info(update: Update, context: ContextTypes.DEFAULT_TYPE, index: int):
    """Display comprehensive player information"""
    results = context.user_data.get('search_results', [])
    
    if not results or index < 0 or index >= len(results):
        await update.message.reply_text("Invalid player index")
        return
    
    player = results[index]
    
    # Build comprehensive player profile
    player_text = (
        f"👤 <b>{player['name']}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"\n<b>📍 TEAM INFO</b>\n"
        f"🌍 Country: <b>{player.get('country', 'N/A')}</b>\n"
        f"⚽ Club: <b>{player.get('club', 'N/A')}</b>\n"
        f"👕 Position: <b>{player.get('position', 'N/A')}</b>\n"
        f"#️⃣ Jersey: <b>{player.get('number', 'N/A')}</b>\n"
        f"\n<b>📊 PLAYER STATS</b>\n"
        f"⚡ Age: <b>{player.get('age', 'N/A')}</b>\n"
        f"📏 Height: <b>{player.get('height', 'N/A')}</b>\n"
        f"🦶 Preferred Foot: <b>{player.get('foot', 'N/A')}</b>\n"
        f"\n<b>🎯 CAREER STATISTICS</b>\n"
        f"⚽ Goals: <b>{player.get('goals', 'N/A')}</b>\n"
        f"🤝 Assists: <b>{player.get('assists', 'N/A')}</b>\n"
        f"🎮 Appearances: <b>{player.get('appearances', 'N/A')}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━"
    )
    
    if update.callback_query:
        await update.callback_query.edit_message_text(
            text=player_text,
            parse_mode="HTML",
            reply_markup=player_info_keyboard(index, len(results))
        )
    else:
        await update.message.reply_text(
            player_text,
            parse_mode="HTML",
            reply_markup=player_info_keyboard(index, len(results))
        )


@async_log_function_call
async def player_navigation_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle player navigation callbacks"""
    query = update.callback_query
    await query.answer()
    
    data = query.data or ""
    
    if data == "back_to_menu":
        await query.edit_message_text("Select an option:", reply_markup=create_menu_keyboard())
        context.user_data['search_results'] = []
        context.user_data['current_player_index'] = 0
        return
    
    if data == "new_search":
        context.user_data['searching'] = True
        await query.edit_message_text("🔍 Enter player name, club, or country:")
        return
    
    if data.startswith("player_prev:"):
        current_index = int(data.split(":")[1])
        new_index = max(0, current_index - 1)
        context.user_data['current_player_index'] = new_index
        await display_player_info(update, context, new_index)
    
    elif data.startswith("player_next:"):
        current_index = int(data.split(":")[1])
        results = context.user_data.get('search_results', [])
        new_index = min(len(results) - 1, current_index + 1)
        context.user_data['current_player_index'] = new_index
        await display_player_info(update, context, new_index)




@async_log_function_call
async def handle_footballer_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle footballer input step by step and save it to footballers.json."""
    current_state = context.user_data.get('state')
    text = (update.message.text or "").strip()

    if not text:
        await update.message.reply_text("Please enter a value.")
        return

    def parse_number(value: str) -> int:
        try:
            return int(value)
        except ValueError as exc:
            raise ValueError("Please enter a valid number.") from exc

    if current_state == 'delete_footballer_name':
        deleted = delete_footballer_from_json(text)
        context.user_data.pop('state', None)
        if deleted:
            await update.message.reply_text(f"✅ Deleted footballer: {text}")
        else:
            await update.message.reply_text(f"⚠️ Footballer not found: {text}")
        return

    if current_state == 'name_state':
        context.user_data['name'] = text
        context.user_data['state'] = 'country_state'
        await update.message.reply_text("Please enter the footballer's country:")

    elif current_state == 'country_state':
        context.user_data['country'] = text
        context.user_data['state'] = 'club_state'
        await update.message.reply_text("Please enter the footballer's club:")

    elif current_state == 'club_state':
        context.user_data['club'] = text
        context.user_data['state'] = 'position_state'
        await update.message.reply_text("Please enter the footballer's position:")

    elif current_state == 'position_state':
        context.user_data['position'] = text
        context.user_data['state'] = 'number_state'
        await update.message.reply_text("Please enter the footballer's number:")

    elif current_state == 'number_state':
        try:
            context.user_data['number'] = parse_number(text)
        except ValueError as exc:
            await update.message.reply_text(str(exc))
            return
        context.user_data['state'] = 'age_state'
        await update.message.reply_text("Please enter the footballer's age:")

    elif current_state == 'age_state':
        try:
            context.user_data['age'] = parse_number(text)
        except ValueError as exc:
            await update.message.reply_text(str(exc))
            return
        context.user_data['state'] = 'height_state'
        await update.message.reply_text("Please enter the footballer's height (for example: 180 cm):")

    elif current_state == 'height_state':
        context.user_data['height'] = text
        context.user_data['state'] = 'foot_state'
        await update.message.reply_text("Please enter the footballer's preferred foot:")

    elif current_state == 'foot_state':
        context.user_data['foot'] = text
        context.user_data['state'] = 'goals_state'
        await update.message.reply_text("Please enter the footballer's goals:")

    elif current_state == 'goals_state':
        try:
            context.user_data['goals'] = parse_number(text)
        except ValueError as exc:
            await update.message.reply_text(str(exc))
            return
        context.user_data['state'] = 'assists_state'
        await update.message.reply_text("Please enter the footballer's assists:")

    elif current_state == 'assists_state':
        try:
            context.user_data['assists'] = parse_number(text)
        except ValueError as exc:
            await update.message.reply_text(str(exc))
            return
        context.user_data['state'] = 'appearances_state'
        await update.message.reply_text("Please enter the footballer's appearances:")

    elif current_state == 'appearances_state':
        try:
            context.user_data['appearances'] = parse_number(text)
        except ValueError as exc:
            await update.message.reply_text(str(exc))
            return

        footballer_data = {
            'name': context.user_data.get('name', ''),
            'country': context.user_data.get('country', ''),
            'club': context.user_data.get('club', ''),
            'position': context.user_data.get('position', ''),
            'number': context.user_data.get('number', 0),
            'age': context.user_data.get('age', 0),
            'height': context.user_data.get('height', ''),
            'foot': context.user_data.get('foot', ''),
            'goals': context.user_data.get('goals', 0),
            'assists': context.user_data.get('assists', 0),
            'appearances': context.user_data.get('appearances', 0),
        }
        save_footballer_to_json(footballer_data)
        await update.message.reply_text("✅ Footballer successfully added to footballers.json")

        context.user_data.pop('state', None)
        for key in ['name', 'country', 'club', 'position', 'number', 'age', 'height', 'foot', 'goals', 'assists', 'appearances']:
            context.user_data.pop(key, None)



if __name__ == "__main__":
    main()
    