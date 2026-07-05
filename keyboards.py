from telegram import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def create_menu_keyboard():
    """Create main menu keyboard for football bot"""
    keyboard = [
        ["⚽ Upcoming Matches", "📊 Standings"],
        ["📰 Football News", "❤️ Favorite Teams"],
        ["➕ Add footballer", "❌ Delete footballer"],
        ["⭐ Manage Favorites", "🔍 Search Player"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def create_favorites_management_keyboard():
    """Create a keyboard for managing favorite teams and players."""
    keyboard = [
        ["➕ Add favorite team", "➕ Add favorite player"],
        ["❌ Delete favorite team", "❌ Delete favorite player"],
        ["🔙 Back to Menu"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def match_details_keyboard(match_id: str):
    """Create inline keyboard for match details"""
    keyboard = [
        [InlineKeyboardButton(text="📋 Details", callback_data=f"details:{match_id}")],
        [InlineKeyboardButton(text="⭐ Add to Favorites", callback_data=f"add_favorite:{match_id}")],
        [InlineKeyboardButton(text="📤 Share", callback_data=f"share:{match_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)


def pagination_keyboard(page: int, total_pages: int):
    """Create pagination keyboard"""
    keyboard = []
    if page > 1:
        keyboard.append(InlineKeyboardButton(text="⟵", callback_data=f"page:{page-1}"))
    keyboard.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="noop"))
    if page < total_pages:
        keyboard.append(InlineKeyboardButton(text="⟶", callback_data=f"page:{page+1}"))
    return InlineKeyboardMarkup([keyboard])


def filters_keyboard(teams: list):
    """Create keyboard for filtering by teams"""
    keyboard = []
    for team in teams:
        keyboard.append([InlineKeyboardButton(text=team, callback_data=f"filter:team:{team}")])
    keyboard.append([InlineKeyboardButton(text="❌ Clear Filters", callback_data="filter:clear")])
    return InlineKeyboardMarkup(keyboard)


def confirm_keyboard(action: str, item_id: str):
    """Create confirmation keyboard"""
    keyboard = [
        [
            InlineKeyboardButton(text="✅ Yes", callback_data=f"confirm:{action}:{item_id}"),
            InlineKeyboardButton(text="❌ No", callback_data="cancel")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def player_info_keyboard(player_index: int, total_players: int):
    """Create keyboard for player info navigation"""
    keyboard = []
    buttons = []
    if player_index > 0:
        buttons.append(InlineKeyboardButton(text="⟵ Previous", callback_data=f"player_prev:{player_index}"))
    buttons.append(InlineKeyboardButton(text=f"{player_index + 1}/{total_players}", callback_data="noop"))
    if player_index < total_players - 1:
        buttons.append(InlineKeyboardButton(text="Next ⟶", callback_data=f"player_next:{player_index}"))
    keyboard.append(buttons)
    keyboard.append([InlineKeyboardButton(text="🔙 Back to Menu", callback_data="back_to_menu")])
    return InlineKeyboardMarkup(keyboard)


def search_again_keyboard():
    """Create keyboard for search actions"""
    keyboard = [
        [InlineKeyboardButton(text="🔍 New Search", callback_data="new_search")],
        [InlineKeyboardButton(text="🔙 Back to Menu", callback_data="back_to_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)