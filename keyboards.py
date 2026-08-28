from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

class FilmCallback(CallbackData, prefix="film", sep=";"):
    id: int
    name: str

class DeleteFilmCallback(CallbackData, prefix="del_film", sep=";"):
    id: int

def films_keyboard_markup(films_list: list[dict]):
    builder = InlineKeyboardBuilder()
    
    for index, film_data in enumerate(films_list):
        film_id = film_data.get("id", index)
        callback_data = FilmCallback(id=film_id, name=film_data["name"])
        builder.button(
            text=f"{callback_data.name}",
            callback_data=callback_data.pack()
        )
        
    builder.adjust(1, repeat=True)
    return builder.as_markup()

def film_detail_keyboard(film_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(
        text="❌ Видалити фільм",
        callback_data=DeleteFilmCallback(id=film_id).pack()
    )
    return builder.as_markup()