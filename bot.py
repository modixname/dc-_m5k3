import os
import asyncio
import logging
import sys
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import Message, CallbackQuery, URLInputFile
from aiogram.fsm.context import FSMContext

from commands import (
    START_COMMAND, FILMS_COMMAND, ADD_FILM_COMMAND, SEARCH_COMMAND, 
    SEARCH_ACTOR_COMMAND, FILTER_COMMAND,
    START_BOT_COMMAND, FILMS_BOT_COMMAND, ADD_FILM_BOT_COMMAND, 
    SEARCH_BOT_COMMAND, SEARCH_ACTOR_BOT_COMMAND, FILTER_BOT_COMMAND
)
from data import (
    get_films, add_film_to_json, delete_film_by_id, 
    search_films_by_actor, filter_films
)
from keyboards import films_keyboard_markup, film_detail_keyboard, FilmCallback, DeleteFilmCallback
from models import Film
from states import AddFilmState, SearchState, SearchActorState, FilterState

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

dp = Dispatcher()

@dp.message(START_COMMAND)
async def start(message: Message) -> None:
    await message.answer(
        f"Вітаю, {html.bold(message.from_user.full_name)}!\n"
        f"Бот для керування фільмотекою працює."
    )

@dp.message(FILMS_COMMAND)
async def films(message: Message) -> None:
    data = get_films()
    if not data:
        await message.answer("Фільмотека порожня.")
        return
    markup = films_keyboard_markup(films_list=data)
    await message.answer("Перелік фільмів:", reply_markup=markup)

# --- Завдання 1: Пошук за актором ---
@dp.message(SEARCH_ACTOR_COMMAND)
async def start_search_actor(message: Message, state: FSMContext) -> None:
    await state.set_state(SearchActorState.actor_name)
    await message.answer("Введіть ім'я або прізвище актора:")

@dp.message(SearchActorState.actor_name)
async def process_search_actor(message: Message, state: FSMContext) -> None:
    actor = message.text
    if not actor or not actor.strip():
        await message.answer("⚠️ Ім'я актора не може бути порожнім! Спробуйте ще раз.")
        return
        
    results = search_films_by_actor(actor)
    await state.clear()
    
    if not results:
        await message.answer(f"❌ Фільмів за участю '{actor}' не знайдено.")
        return
        
    markup = films_keyboard_markup(films_list=results)
    await message.answer(f"🎬 Фільми за участю '{actor}':", reply_markup=markup)

# --- Завдання 2: Фільтрація за жанром і роком ---
@dp.message(FILTER_COMMAND)
async def start_filter(message: Message, state: FSMContext) -> None:
    await state.set_state(FilterState.genre)
    await message.answer("Введіть жанр для фільтрації (або відправте '-' щоб пропустити):")

@dp.message(FilterState.genre)
async def process_filter_genre(message: Message, state: FSMContext) -> None:
    genre = message.text.strip()
    if genre == '-':
        genre = None
    await state.update_data(genre=genre)
    await state.set_state(FilterState.year)
    await message.answer("Введіть рік випуску (або відправте '-' щоб пропустити):")

@dp.message(FilterState.year)
async def process_filter_year(message: Message, state: FSMContext) -> None:
    year_text = message.text.strip()
    year = None
    
    if year_text != '-':
        try:
            year = int(year_text)
            if year < 1888 or year > 2100:
                await message.answer("⚠️ Введіть коректний рік (наприклад, 2023)!")
                return
        except ValueError:
            await message.answer("⚠️ Рік має бути цілим числом! Спробуйте ще раз.")
            return

    data = await state.get_data()
    genre = data.get("genre")
    await state.clear()
    
    results = filter_films(genre=genre, year=year)
    if not results:
        await message.answer("❌ За вашими критеріями фільмів не знайдено.")
        return
        
    markup = films_keyboard_markup(films_list=results)
    await message.answer("🔍 Результати фільтрації:", reply_markup=markup)

# --- Завдання 3: Видалення з обробкою винятків ---
@dp.callback_query(DeleteFilmCallback.filter())
async def process_delete_film(callback: CallbackQuery, callback_data: DeleteFilmCallback) -> None:
    try:
        success = delete_film_by_id(callback_data.id)
        if success:
            await callback.message.answer("✅ Фільм успішно видалено!")
    except ValueError as ve:
        await callback.message.answer(f"⚠️ Помилка даних: {ve}")
    except IndexError as ie:
        await callback.message.answer(f"❌ Помилка пошуку: {ie}")
    except Exception as e:
        await callback.message.answer(f"❌ Сталася непередбачувана помилка при видаленні.")
    
    await callback.answer()

@dp.callback_query(FilmCallback.filter())
async def callb_film(callback: CallbackQuery, callback_data: FilmCallback) -> None:
    film_id = callback_data.id
    film_data = get_films(film_id=film_id)
    if not film_data:
        await callback.message.answer("Фільм не знайдено.")
        await callback.answer()
        return

    film = Film(**film_data)
    text = (
        f"🎬 Фільм: {film.name}\n"
        f"📝 Опис: {film.description}\n"
        f"⭐ Рейтинг: {film.rating}\n"
        f"🎭 Жанр: {film.genre}\n"
        f"👥 Актори: {', '.join(film.actors)}\n"
    )
    
    try:
        await callback.message.answer_photo(
            caption=text,
            photo=URLInputFile(film.poster, filename=f"{film.name}_poster.jpg"),
            reply_markup=film_detail_keyboard(film_id=film_id)
        )
    except Exception:
        await callback.message.answer(text, reply_markup=film_detail_keyboard(film_id=film_id))
    
    await callback.answer()

async def main() -> None:
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await bot.set_my_commands([
        START_BOT_COMMAND,
        FILMS_BOT_COMMAND,
        ADD_FILM_BOT_COMMAND,
        SEARCH_BOT_COMMAND,
        SEARCH_ACTOR_BOT_COMMAND,
        FILTER_BOT_COMMAND
    ])
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())