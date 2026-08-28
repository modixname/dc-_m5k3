from aiogram.fsm.state import State, StatesGroup

class AddFilmState(StatesGroup):
    name = State()
    description = State()
    rating = State()
    genre = State()
    actors = State()
    poster = State()

class SearchState(StatesGroup):
    query = State()

class SearchActorState(StatesGroup):
    actor_name = State()

class FilterState(StatesGroup):
    genre = State()
    year = State()