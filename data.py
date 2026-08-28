import json
from typing import Optional, Union, List, Dict, Any

def get_films(file_path: str = "data.json", film_id: Optional[int] = None) -> Union[List[dict], dict]:
    try:
        with open(file_path, 'r', encoding='utf-8') as fp:
            data = json.load(fp)
            films = data.get("films", [])
    except (FileNotFoundError, json.JSONDecodeError):
        films = []
        
    if film_id is not None:
        if isinstance(film_id, int) and 0 <= film_id < len(films):
            return films[film_id]
        return {}
    return films

def save_films(films: List[dict], file_path: str = "data.json") -> None:
    with open(file_path, 'w', encoding='utf-8') as fp:
        json.dump({"films": films}, fp, ensure_ascii=False, indent=2)

def add_film_to_json(film_data: dict, file_path: str = "data.json") -> None:
    films = get_films(file_path)
    if isinstance(films, list):
        films.append(film_data)
        save_films(films, file_path)

# --- Завдання 1: Пошук за актором ---
def search_films_by_actor(actor_name: str, file_path: str = "data.json") -> List[dict]:
    if not actor_name or not actor_name.strip():
        return []
    
    films = get_films(file_path)
    actor_name = actor_name.strip().lower()
    results = []
    
    if isinstance(films, list):
        for index, film in enumerate(films):
            actors = [a.lower() for a in film.get("actors", [])]
            # Перевіряємо наявність у списку акторів або в описі фільму
            description = film.get("description", "").lower()
            
            if any(actor_name in a for a in actors) or (actor_name in description):
                film_with_id = film.copy()
                film_with_id["id"] = index
                results.append(film_with_id)
                
    return results

# --- Завдання 2: Фільтрація за кількома критеріями (Жанр та Рік) ---
def filter_films(genre: Optional[str] = None, year: Optional[int] = None, file_path: str = "data.json") -> List[dict]:
    films = get_films(file_path)
    results = []
    
    if isinstance(films, list):
        for index, film in enumerate(films):
            match_genre = True
            match_year = True
            
            if genre and genre.strip():
                match_genre = genre.strip().lower() in film.get("genre", "").lower()
                
            if year is not None:
                match_year = film.get("year") == year
                
            if match_genre and match_year:
                film_with_id = film.copy()
                film_with_id["id"] = index
                results.append(film_with_id)
                
    return results

# --- Завдання 3: Обробка винятків та перевірка даних для видалення та редагування ---
def delete_film_by_id(film_id: Any, file_path: str = "data.json") -> bool:
    # Перевіряємо тип і значення ID
    if film_id is None:
        raise ValueError("ID фільму не може бути порожнім.")
    
    try:
        film_id = int(film_id)
    except (ValueError, TypeError):
        raise ValueError("ID фільму має бути цілим числом.")
        
    films = get_films(file_path)
    if isinstance(films, list):
        if 0 <= film_id < len(films):
            films.pop(film_id)
            save_films(films, file_path)
            return True
        else:
            raise IndexError(f"Фільм з ID {film_id} не знайдено у базі даних.")
            
    return False

def edit_film_by_id(film_id: Any, new_data: dict, file_path: str = "data.json") -> bool:
    if film_id is None:
        raise ValueError("ID фільму не може бути порожнім.")
        
    try:
        film_id = int(film_id)
    except (ValueError, TypeError):
        raise ValueError("ID фільму має бути цілим числом.")
        
    if not new_data or not isinstance(new_data, dict):
        raise ValueError("Дані для оновлення не можуть бути порожніми.")
        
    films = get_films(file_path)
    if isinstance(films, list):
        if 0 <= film_id < len(films):
            # Оновлюємо лише передані поля
            films[film_id].update(new_data)
            save_films(films, file_path)
            return True
        else:
            raise IndexError(f"Фільм з ID {film_id} не знайдено у базі даних.")
            
    return False