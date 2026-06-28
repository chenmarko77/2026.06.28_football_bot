from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.types import ReplyKeyboardRemove, KeyboardButton

from commands import bot_commands

def create_menu_keyboard(text: str = "Menu"):
    builder = ReplyKeyboardBuilder()
    bot_commands = ["старт", "допомога", "про бота", "фільми", "помножити", "додати_фільм"]
    for com in bot_commands:
        builder.add(KeyboardButton(text=f"{com}"))
    return builder.as_markup(resize_keyboard=True)


def about_inline_keyboard(test: str):
    builder = InlineKeyboardBuilder()
    builder.button(text=test, callback_data="about_bot")
    return builder.as_markup()


def movie_result_keyboard(movie_id: str):
    builder = InlineKeyboardBuilder()
    builder.button(text="Деталі", callback_data=f"details:{movie_id}")
    builder.button(text="Додати в список", callback_data=f"add:{movie_id}")
    builder.button(text="Поділитись", callback_data=f"share:{movie_id}")
    return builder.as_markup()


def pagination_keyboard(page: int, total_pages: int):
    builder = InlineKeyboardBuilder()
    if page > 1:
        builder.button(text="⟵", callback_data=f"page:{page-1}")
    builder.button(text=f"{page}/{total_pages}", callback_data="noop")
    if page < total_pages:
        builder.button(text="⟶", callback_data=f"page:{page+1}")
    return builder.as_markup()


def filters_keyboard(genres: list):
    builder = InlineKeyboardBuilder()
    for g in genres:
        builder.button(text=g, callback_data=f"filter:genre:{g}")
    builder.button(text="Скинути фільтри", callback_data="filter:clear")
    return builder.as_markup()


def confirm_keyboard(action: str, movie_id: str):
    builder = InlineKeyboardBuilder()
    builder.button(text="Так", callback_data=f"confirm:{action}:{movie_id}")
    builder.button(text="Ні", callback_data="cancel")
    return builder.as_markup()
