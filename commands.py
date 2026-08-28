from aiogram.filters import Command
from aiogram.types.bot_command import BotCommand

START_COMMAND = Command('start')
FILMS_COMMAND = Command('films')
ADD_FILM_COMMAND = Command('add_film')
SEARCH_COMMAND = Command('search')
SEARCH_ACTOR_COMMAND = Command('search_by_actor')
FILTER_COMMAND = Command('filter')

START_BOT_COMMAND = BotCommand(command='start', description="Почати розмову")
FILMS_BOT_COMMAND = BotCommand(command='films', description="Перегляд списку фільмів")
ADD_FILM_BOT_COMMAND = BotCommand(command='add_film', description="Додати новий фільм")
SEARCH_BOT_COMMAND = BotCommand(command='search', description="Пошук фільмів за назвою")
SEARCH_ACTOR_BOT_COMMAND = BotCommand(command='search_by_actor', description="Пошук фільмів за актором")
FILTER_BOT_COMMAND = BotCommand(command='filter', description="Фільтрація за жанром і роком")