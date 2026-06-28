import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(filename)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot_logger.log", mode="w", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

import asyncio
import logging
import sys
from os import getenv
from aiogram import Bot, Dispatcher, html, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import Message
from commands import *
from config import TOKEN
from keyboards import about_inline_keyboard, create_menu_keyboard
from models import Film
from states import AddFilmState
from decor import async_log_function_call, sync_log_function_call
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from commands import bot_commands, START, UPCOMING_MATCHES, STANDINGS, NEWS, FAVORITE_TEAMS
import json

with open("footballers.json", "r", encoding="utf-8") as file:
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

async def footballers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = "List of Footballers:\n"
    for player in footballers:
        message += f"- {player['name']}\n"
    await update.message.reply_text(message)

def main():
    app = Application.builder().token(TOKEN).build()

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
    app.run_polling()

if __name__ == "__main__":
    main()