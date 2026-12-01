from .pokeapi_client import (
    get_pokemon_moves,
    get_move_details,
    VERSION_GROUP_GENERATION,
)
from .database import get_team_pokemon, update_team_moves, update_team_pokemon_metadata


def get_move_pool_for_team_pokemon(user_id: int, team_id: int):
    """Carrega o movepool compatível para um Pokémon do time e revalida os golpes salvos.

    Returns:
        dict with keys: pool (dict with version_group, generation, moves, failed_moves),
        saved_moves (list), removed_moves (list), needs_revalidation (bool).
    """
    team = get_team_pokemon(user_id, team_id)
    if team is None:
        return {"error": "time nao encontrado"}

    pokemon_name = team["pokemon_name"]
    pool = get_pokemon_moves(pokemon_name)

    if pool is None:
        return {"error": "erro na API da PokéErro", "pool": None, "saved_moves": team["moves"],
                "removed_moves": [], "needs_revalidation": False}

    version_group = pool["version_group"]
    generation = pool.get("generation", 0)

    # Revalida os golpes salvos contra o pool compatível.
    # Slots vazios podem ser representados por None; eles são preservados para
    # que a posição escolhida pelo usuário (slot 0-3) não seja deslocada.
    saved_moves = team["moves"] or []
    removed_moves = []

    allowed_ids = {m["id"] for m in pool["moves"] if m.get("id") is not None}
    kept = []
    for m in saved_moves:
        if m is None:
            kept.append(None)
            continue

        mid = m.get("id")
        if mid is not None and mid in allowed_ids:
            # Atualiza os detalhes do golpe com os do pool
            pool_move = next((p for p in pool["moves"] if p.get("id") == mid), None)
            kept.append(pool_move or m)
        else:
            removed_moves.append(m)

    # Remove None's no final para não gravar slots vazios sobrando
    while kept and kept[-1] is None:
        kept.pop()

    # Se algum golpe foi removido, atualiza o banco
    if removed_moves or len(kept) != len(saved_moves) or team["moves_version_group"] != version_group:
        # Atualiza o banco de dados
        update_team_moves(user_id, team_id, kept, version_group)
        # Atualiza também o pokemon_id e types se necessário
        update_team_pokemon_metadata(user_id, team_id,
                                     pool.get("pokemon_id"),
                                     pool.get("types"))

    return {
        "pool": pool,
        "saved_moves": kept,
        "removed_moves": removed_moves,
        "needs_revalidation": len(removed_moves) > 0 or len(kept) != len(saved_moves),
    }


def save_team_moves(user_id: int, team_id: int, move_refs: list):
    """Salva a seleção de golpes para um Pokémon do time.

    move_refs: lista de referências (IDs ints ou nomes string). Um valor None
    representa um slot vazio e é preservado para manter a posição (0-3).
    Retorna (sucesso, mensagem, golpes_salvos).
    """
    # Busca o time e o pool
    team = get_team_pokemon(user_id, team_id)
    if team is None:
        return False, "time nao encontrado", []

    pool = get_pokemon_moves(team["pokemon_name"])
    if pool is None:
        return False, "erro ao carregar golpes da PokéErro", []

    # Normaliza as referências: aceita int (ID), string (nome/exibição) ou None (vazio)
    resolved = []
    seen_ids = set()
    filled = 0

    for ref in move_refs:
        if ref is None:
            resolved.append(None)
            continue

        if isinstance(ref, int):
            # Busca por ID no pool
            move = next((m for m in pool["moves"] if m.get("id") == ref), None)
        elif isinstance(ref, str):
            # Busca por nome (case-insensitive) ou display_name
            move = next(
                (m for m in pool["moves"]
                 if m.get("name", "").lower() == ref.lower()
                 or m.get("display_name", "").lower() == ref.lower()),
                None
            )
        else:
            move = None

        if move is None:
            return False, f"golpe '{ref}' nao encontrado ou incompatível", resolved

        # Evita duplicatas por ID
        if move.get("id") in seen_ids:
            return False, f"golpe duplicado: {move.get('name')}", resolved
        seen_ids.add(move.get("id"))
        resolved.append(move)
        filled += 1

    # Valida limite de 4 golpes
    if filled > 4:
        return False, f"limite maximo de 4 golpes excedido (tem {filled})", resolved

    # Remove None's no final (slots vazios sobrando não precisam ser gravados)
    while resolved and resolved[-1] is None:
        resolved.pop()

    # Se a lista estiver vazia, limpa os golpes
    if filled == 0:
        ok = update_team_moves(user_id, team_id, [], pool["version_group"])
        return ok, "golpes limpos", []

    # Salva os golpes selecionados preservando os slots vazios
    ok = update_team_moves(user_id, team_id, resolved, pool["version_group"])
    if ok:
        return True, "golpes salvos com sucesso", resolved
    else:
        return False, "falha ao salvar golpes", resolved

def get_team_snapshot(user_id: int):
    from core.database import get_user_team
    from core.pokeapi_client import get_pokemon_moves
    team = get_user_team(user_id)
    snapshot_teams = []
    for team_entry in team:
        pokemon_id = team_entry.get('pokemon_id')
        types = team_entry.get('types', [])
        moves = team_entry.get('moves', [])
        version_group = team_entry.get('moves_version_group', '')
        if not pokemon_id or not types:
            pokemon_info = get_pokemon_moves(team_entry['pokemon_name'])
            if pokemon_info:
                if not pokemon_id:
                    pokemon_id = pokemon_info.get('pokemon_id')
                if not types:
                    types = pokemon_info.get('types', [])
        processed_moves = []
        for move in moves or []:
            if move is None:
                processed_moves.append(None)
                continue
            processed_moves.append({
                'id': move.get('id'),
                'name': move.get('name'),
                'type': move.get('type'),
                'damage_class': move.get('damage_class'),
                'power': move.get('power'),
                'accuracy': move.get('accuracy'),
                'pp': move.get('pp'),
                'effect': move.get('effect'),
                'meta': move.get('meta'),
                'stat_changes': move.get('stat_changes', []),
                'learn_methods': move.get('learn_methods', []),
                'level_learned_at': move.get('level_learned_at', 0),
            })
        snapshot_teams.append({
            'team_id': team_entry.get('team_id'),
            'pokemon_id': pokemon_id,
            'name': team_entry.get('pokemon_name'),
            'sprite_url': team_entry.get('sprite_url'),
            'types': types,
            'stats': team_entry.get('stats', {}),
            'moves_version_group': version_group,
            'moves': processed_moves,
        })
    return {
        'team': snapshot_teams,
        'version_group': version_group if snapshot_teams else None,
        'generation': VERSION_GROUP_GENERATION.get(version_group) if version_group else None,
    }
