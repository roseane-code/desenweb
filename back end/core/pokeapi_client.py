import requests
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "https://pokeapi.co/api/v2"
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "cache")

# Versões prioritárias (do mais novo para o mais antigo)
VERSION_GROUP_PRIORITY = [
    "scarlet-violet",
    "sword-shield",
    "ultra-sun-ultra-moon",
    "sun-moon",
    "omega-ruby-alpha-sapphire",
    "x-y",
    "black-2-white-2",
    "black-white",
    "heartgold-soulsilver",
    "platinum",
    "diamond-pearl",
    "emerald",
    "firered-leafgreen",
    "ruby-sapphire",
    "crystal",
    "gold-silver",
    "yellow",
    "red-blue",
]

# Geração correspondente a cada versão principal
VERSION_GROUP_GENERATION = {
    "scarlet-violet": 9,
    "sword-shield": 8,
    "ultra-sun-ultra-moon": 7,
    "sun-moon": 7,
    "omega-ruby-alpha-sapphire": 6,
    "x-y": 6,
    "black-2-white-2": 5,
    "black-white": 5,
    "heartgold-soulsilver": 4,
    "platinum": 4,
    "diamond-pearl": 4,
    "emerald": 3,
    "firered-leafgreen": 3,
    "ruby-sapphire": 3,
    "crystal": 2,
    "gold-silver": 2,
    "yellow": 1,
    "red-blue": 1,
}

MOVE_CACHE_VERSION = 1


def _ensure_cache_dir():
    os.makedirs(CACHE_DIR, exist_ok=True)


def _cache_path(name_or_id):
    return os.path.join(CACHE_DIR, f"{str(name_or_id).lower()}.json")


def _read_cache(name_or_id):
    path = _cache_path(name_or_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def _write_cache(name_or_id, data):
    _ensure_cache_dir()
    path = _cache_path(name_or_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _cache_path_move(move_name):
    return os.path.join(CACHE_DIR, f"move_{move_name.lower().replace(' ', '-')}.json")


def _read_cache_move(move_name):
    path = _cache_path_move(move_name)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def _write_cache_move(move_name, data):
    _ensure_cache_dir()
    path = _cache_path_move(move_name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _cache_path_move_pool(cache_key):
    return os.path.join(CACHE_DIR, f"{cache_key.lower().replace(' ', '-')}.json")


def _read_cache_move_pool(cache_key):
    path = _cache_path_move_pool(cache_key)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def _write_cache_move_pool(cache_key, data):
    _ensure_cache_dir()
    path = _cache_path_move_pool(cache_key)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_move_details(move_name_or_id, force_refresh=False):
    """Busca e normaliza os detalhes de um golpe da PokéAPI."""
    if not force_refresh:
        cached = _read_cache_move(move_name_or_id)
        if cached and cached.get("cache_version") == MOVE_CACHE_VERSION:
            return cached

    try:
        resp = requests.get(f"{BASE_URL}/move/{move_name_or_id}", timeout=15)
        resp.raise_for_status()
        raw = resp.json()
    except requests.RequestException:
        return None

    en_entry = next(
        (e for e in raw.get("effect_entries", []) if e.get("language", {}).get("name") == "en"),
        None
    )
    short_effect = en_entry.get("short_effect") if en_entry else None
    if short_effect is None:
        short_effect = raw.get("effect")

    meta = raw.get("meta", {})
    meta_norm = {}
    for key in ["ailment", "category", "drain", "healing", "crit_rate",
                "ailment_chance", "flinch_chance", "stat_chance",
                "min_hits", "max_hits", "min_turns", "max_turns"]:
        val = meta.get(key)
        meta_norm[key] = val.get("name") if isinstance(val, dict) else val

    stat_changes = []
    for sc in raw.get("stat_changes", []):
        stat_changes.append({
            "stat": sc.get("stat", {}).get("name"),
            "change": sc.get("change", 0)
        })

    result = {
        "cache_version": MOVE_CACHE_VERSION,
        "id": raw.get("id"),
        "name": raw.get("name"),
        "display_name": raw.get("name").replace("-", " ").title(),
        "type": raw.get("type", {}).get("name"),
        "damage_class": raw.get("damage_class", {}).get("name"),
        "power": raw.get("power"),
        "accuracy": raw.get("accuracy"),
        "pp": raw.get("pp"),
        "priority": raw.get("priority", 0),
        "effect_chance": raw.get("effect_chance"),
        "effect": short_effect,
        "meta": meta_norm,
        "stat_changes": stat_changes,
    }
    if not force_refresh:
        _write_cache_move(move_name_or_id, result)
    return result


def _fetch_move_detail(move_name):
    """Função auxiliar para busca paralela de detalhes de golpe."""
    detail = get_move_details(move_name)
    return move_name, detail


def _resolve_version_group(raw_pokemon, requested=None):
    """Resolve a versão compatível para o Pokémon usando a cadeia de prioridade."""
    if requested:
        for m in raw_pokemon.get("moves", []):
            vgs = [v['version_group']['name'] for v in m.get('version_group_details', [])]
            if requested in vgs:
                return requested
        return None

    for vg in VERSION_GROUP_PRIORITY:
        has_moves = False
        for m in raw_pokemon.get("moves", []):
            vgs = [v['version_group']['name'] for v in m.get('version_group_details', [])]
            if vg in vgs:
                has_moves = True
                break
        if has_moves:
            return vg
    return None


def get_pokemon_moves(name_or_id, version_group=None, force_refresh=False):
    """Retorna o movepool compatível de um Pokémon, filtrado pela versão."""
    name_or_id = str(name_or_id).lower().strip()

    if not force_refresh:
        if version_group:
            cache_key = f"movepool_{name_or_id}_{version_group}"
        else:
            cache_key = f"movepool_{name_or_id}"
        cached = _read_cache_move_pool(cache_key)
        if cached and cached.get("cache_version") == MOVE_CACHE_VERSION:
            return cached

    try:
        resp = requests.get(f"{BASE_URL}/pokemon/{name_or_id}", timeout=15)
        resp.raise_for_status()
        raw_pokemon = resp.json()
    except requests.RequestException:
        return None

    if version_group:
        selected_vg = version_group
    else:
        selected_vg = _resolve_version_group(raw_pokemon)

    if not selected_vg:
        selected_vg = VERSION_GROUP_PRIORITY[-1] if VERSION_GROUP_PRIORITY else None

    compatible_moves_raw = []
    for m in raw_pokemon.get("moves", []):
        vgs = [v['version_group']['name'] for v in m.get('version_group_details', [])]
        if selected_vg in vgs:
            move_name = m['move']['name']
            compatible_moves_raw.append(move_name)

    seen = set()
    unique_moves = []
    for name in compatible_moves_raw:
        if name not in seen:
            seen.add(name)
            unique_moves.append(name)

    unique_move_details = {}
    failed_moves = []
    if unique_moves:
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = {executor.submit(_fetch_move_detail, name): name for name in unique_moves}
            for future in as_completed(futures):
                try:
                    name, detail = future.result()
                    if detail:
                        unique_move_details[name] = detail
                    else:
                        failed_moves.append(name)
                except Exception:
                    failed_moves.append(name)

    moves_list = []
    for name in unique_moves:
        detail = unique_move_details.get(name)
        if detail:
            move_obj = {
                "id": detail.get("id"),
                "name": detail.get("name"),
                "display_name": detail.get("display_name", name.replace("-", " ").title()),
                "type": detail.get("type"),
                "damage_class": detail.get("damage_class"),
                "power": detail.get("power"),
                "accuracy": detail.get("accuracy"),
                "pp": detail.get("pp"),
                "priority": detail.get("priority", 0),
                "effect_chance": detail.get("effect_chance"),
                "effect": detail.get("effect"),
                "meta": detail.get("meta"),
                "stat_changes": detail.get("stat_changes", []),
                "learn_methods": [],
                "level_learned_at": 0,
            }
            moves_list.append(move_obj)

    moves_list.sort(key=lambda m: m["name"])

    result = {
        "pokemon": name_or_id,
        "pokemon_id": raw_pokemon.get("id"),
        "version_group": selected_vg,
        "generation": VERSION_GROUP_GENERATION.get(selected_vg, 0) if selected_vg else None,
        "moves": moves_list,
        "failed_moves": failed_moves,
        "cache_version": MOVE_CACHE_VERSION,
    }

    if not force_refresh:
        if version_group:
            pool_key = f"movepool_{name_or_id}_{selected_vg}"
        else:
            pool_key = f"movepool_{name_or_id}"
        _write_cache_move_pool(pool_key, result)

    return result


def get_pokemon(name_or_id):
    """Busca dados de um Pokémon individual por nome ou ID."""
    name_or_id = str(name_or_id).lower().strip()
    cached = _read_cache(name_or_id)
    if cached:
        return cached

    try:
        resp = requests.get(f"{BASE_URL}/pokemon/{name_or_id}", timeout=10)
        resp.raise_for_status()
        raw = resp.json()
    except requests.RequestException:
        return None

    stats = {s["stat"]["name"]: s["base_stat"] for s in raw.get("stats", [])}
    types = [t["type"]["name"] for t in raw.get("types", [])]

    pokemon = {
        "id": raw["id"],
        "name": raw["name"],
        "types": types,
        "stats": stats,
        "hp": stats.get("hp", 0),
        "attack": stats.get("attack", 0),
        "defense": stats.get("defense", 0),
        "sp_attack": stats.get("special-attack", 0),
        "sp_defense": stats.get("special-defense", 0),
        "speed": stats.get("speed", 0),
        "sprite_default": raw.get("sprites", {}).get("front_default", ""),
        "sprite_shiny": raw.get("sprites", {}).get("front_shiny", ""),
        "height": raw.get("height", 0) / 10,
        "weight": raw.get("weight", 0) / 10,
    }

    _write_cache(name_or_id, pokemon)
    return pokemon


def get_pokemon_list(limit=1025, offset=0):
    """Busca a lista de Pokémon paginada."""
    cache_key = f"_list_{offset}_{limit}"
    cached = _read_cache(cache_key)
    if cached:
        return cached

    try:
        resp = requests.get(
            f"{BASE_URL}/pokemon",
            params={"limit": limit, "offset": offset},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException:
        return []

    results = [{"id": p["url"].split("/")[-2], "name": p["name"]} for p in data.get("results", [])]
    _write_cache(cache_key, results)
    return results