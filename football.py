import atexit
import ctypes
import logging
import os
import sys
from pathlib import Path

# Add parent directory to path to import states
sys.path.insert(0, str(Path(__file__).parent.parent))

from states import FootballerStates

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

from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram import ReplyKeyboardMarkup, Update
from telegram.error import Conflict
from commands import *
from config import TOKEN
from commands import bot_commands, START, UPCOMING_MATCHES, STANDINGS, NEWS, FAVORITE_TEAMS
import json

# Get the directory of the current script
script_dir = Path(__file__).parent
LOCK_FILE = script_dir / "bot.lock"


def _is_process_running(pid: int) -> bool:
    if pid <= 0:
        return False

    if os.name == "nt":
        handle = ctypes.windll.kernel32.OpenProcess(0x100000, False, pid)
        if not handle:
            return False

        try:
            exit_code = ctypes.c_ulong()
            ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code))
            return exit_code.value == 259
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)

    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def acquire_lock() -> bool:
    if LOCK_FILE.exists():
        try:
            pid = int(LOCK_FILE.read_text(encoding="utf-8").strip())
        except ValueError:
            pid = None

        if pid and _is_process_running(pid):
            logger.error("Another bot instance is already running (PID %s). Exiting.", pid)
            return False

        LOCK_FILE.unlink(missing_ok=True)

    try:
        LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    except OSError as exc:
        logger.error("Could not create lock file: %s", exc)
        return False

    atexit.register(release_lock)
    return True


def release_lock() -> None:
    try:
        if LOCK_FILE.exists():
            pid = int(LOCK_FILE.read_text(encoding="utf-8").strip())
            if pid == os.getpid():
                LOCK_FILE.unlink(missing_ok=True)
    except (ValueError, OSError):
        pass

with open(script_dir / "footballers.json", "r", encoding="utf-8") as file:
    footballers = json.load(file)

for player in footballers:
    print(player["name"])




async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [" Upcoming Matches", " Standings"],
        ["Football News", " Favorite Teams"]
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "Welcome to Football Info Bot!\nChoose an option:",
        reply_markup=reply_markup
    )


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

# /matches command
async def matches(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Upcoming matches:\n"
        "Arsenal vs Chelsea\n"
        "Barcelona vs Real Madrid\n"
        "Bayern vs Dortmund"
    )


async def standings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Premier League Standings:\n"
        "1. Arsenal\n"
        "2. Manchester City\n"
        "3. Liverpool"
    )


async def news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Latest football news:\n"
        "Transfer window updates and match previews."
    )


async def buton_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "Upcoming Matches":
        await matches(update, context)

    elif text == "Standings":
        await standings(update, context)

    elif text == "Football News":
        await news(update, context)

    elif text == "Favorite Teams":
        await update.message.reply_text(
            "Your favorite teams feature will be added soon!"
        )
    
    elif text == "👥 Footballers":
        await add_footballer_handler(update, context)
    
    elif 'state' in context.user_data:
        # User is in the process of adding a footballer
        await handle_footballer_input(update, context)

async def footballers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = "List of Footballers:\n"
    for player in footballers:
        message += f"- {player['name']}\n"
    await update.message.reply_text(message)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    if isinstance(context.error, Conflict):
        logger.warning("Telegram polling conflict: %s", context.error)
        return
    logger.exception("Unhandled error while processing update %s", update, exc_info=context.error)


def main():
    if not acquire_lock():
        return 1

    app = Application.builder().token(TOKEN).build()

    app.add_error_handler(error_handler)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("matches", matches))
    app.add_handler(CommandHandler("standings", standings))
    app.add_handler(CommandHandler("news", news))
    app.add_handler(CommandHandler("favorite_teams", buton_handler))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, buton_handler)
    )

    print("Bot is running...")
    try:
        app.run_polling()
    except Conflict as exc:
        logger.error("Telegram conflict while starting polling: %s", exc)
        return 1
    finally:
        release_lock()

    return 0


async def add_footballer_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start adding a new footballer"""
    context.user_data['state'] = 'name_state'
    await update.message.reply_text("Please enter the footballer's name:")

async def handle_footballer_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle footballer input based on current state"""
    current_state = context.user_data.get('state')
    text = update.message.text
    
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
        context.user_data['number'] = text
        # All data collected, save it
        await update.message.reply_text("Footballer successfully added!")
        # Clear state data
        context.user_data.pop('state', None)
        for key in ['name', 'country', 'club', 'position', 'number']:
            context.user_data.pop(key, None)



if __name__ == "__main__":
    sys.exit(main())