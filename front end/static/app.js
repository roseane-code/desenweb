(function () {
    'use strict';

    var modal = document.getElementById('move-modal');
    if (!modal) return;

    var titleEl = document.getElementById('move-modal-title');
    var filterEl = document.getElementById('move-modal-filter');
    var listEl = document.getElementById('move-modal-list');
    var statusEl = document.getElementById('move-modal-status');

    var poolCache = {};
    var state = {
        card: null,
        teamId: null,
        slot: 0,
        moves: [],
        lastFocus: null
    };

    function movesUrl(teamId) {
        return '/api/my-team/' + encodeURIComponent(teamId) + '/moves';
    }

    function pokemonMovesUrl(card) {
        if (!card) return null;
        var id = (card.getAttribute('data-pokemon-id') || '').trim();
        var name = (card.getAttribute('data-pokemon-name') || '').trim();
        var ref = id || name;
        return ref ? '/api/pokemon/' + encodeURIComponent(ref) + '/moves' : null;
    }

    function fetchJson(url, options) {
        return fetch(url, options || { headers: { 'Accept': 'application/json' } })
            .then(function (res) {
                return res.json().catch(function () { return {}; }).then(function (data) {
                    if (!res.ok || !data.success) {
                        throw new Error(data.message || 'Falha ao carregar golpes.');
                    }
                    return data;
                });
            });
    }

    function normalizeMoves(data) {
        if (Array.isArray(data.compatible_moves)) return data.compatible_moves;
        if (Array.isArray(data.moves)) return data.moves;
        return [];
    }

    function escapeHtml(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function setStatus(message, isError) {
        if (!statusEl) return;
        statusEl.textContent = message || '';
        statusEl.classList.toggle('is-error', !!isError);
    }

    function readSlots(card) {
        var arr = [null, null, null, null];
        card.querySelectorAll('.move-slot').forEach(function (el) {
            var slot = parseInt(el.getAttribute('data-slot'), 10);
            var id = parseInt(el.getAttribute('data-move-id'), 10);
            if (!isNaN(slot) && slot >= 0 && slot < 4 && !isNaN(id)) {
                arr[slot] = id;
            }
        });
        return arr;
    }

    function firstEmptySlot(card) {
        var arr = readSlots(card);
        for (var i = 0; i < arr.length; i++) {
            if (arr[i] == null) return i;
        }
        return 0;
    }

    function activeSlotHtml(move, index) {
        var type = move.type ? String(move.type).toLowerCase() : '';
        var typeText = move.type ? escapeHtml(String(move.type).toUpperCase()) : '??';
        var name = escapeHtml(move.display_name || move.name || 'Golpe');
        var category = escapeHtml(move.damage_class || '');
        var power = (move.power != null) ? move.power : '-';
        var accuracy = (move.accuracy != null) ? (move.accuracy + '%') : '-';
        return '' +
            '<div class="move-info">' +
                '<span class="move-type" style="color: var(--type-' + type + ');">' + typeText + '</span>' +
                '<span class="move-name">' + name + '</span>' +
                '<span class="move-desc">' +
                    '<span class="move-category">' + category + '</span>' +
                    '<span class="move-power">Pwr: ' + power + '</span>' +
                    '<span class="move-accuracy">Acc: ' + accuracy + '</span>' +
                '</span>' +
            '</div>' +
            '<button type="button" class="move-replace-btn" aria-label="Substituir golpe do slot ' + (index + 1) + '" data-slot="' + index + '">Substituir</button>';
    }

    function emptySlotHtml(index) {
        return '' +
            '<div class="empty-slot-msg">Vazio</div>' +
            '<button type="button" class="move-select-btn" aria-label="Selecionar golpe para o slot ' + (index + 1) + '" data-slot="' + index + '">Selecionar</button>';
    }

    function applySlots(card, moves) {
        var grid = card.querySelector('.moves-grid');
        if (!grid) return;
        var slots = grid.querySelectorAll('.move-slot');
        for (var i = 0; i < slots.length; i++) {
            var el = slots[i];
            var move = moves[i];
            el.setAttribute('data-slot', String(i));
            if (move) {
                el.classList.remove('empty');
                el.classList.add('active');
                el.setAttribute('data-move-id', String(move.id));
                el.setAttribute('data-move-name', move.name || '');
                el.innerHTML = activeSlotHtml(move, i);
            } else {
                el.classList.remove('active');
                el.classList.add('empty');
                el.removeAttribute('data-move-id');
                el.removeAttribute('data-move-name');
                el.innerHTML = emptySlotHtml(i);
            }
        }
    }

    function renderPool() {
        var term = (filterEl.value || '').trim().toLowerCase();
        listEl.innerHTML = '';

        if (!state.moves.length) {
            setStatus('Nenhum golpe compatível encontrado para este Pokémon.', true);
            return;
        }

        var filtered = state.moves.filter(function (move) {
            if (!term) return true;
            var haystack = [
                move.display_name || '',
                move.name || '',
                move.type || '',
                move.damage_class || ''
            ].join(' ').toLowerCase();
            return haystack.indexOf(term) !== -1;
        });

        setStatus(filtered.length + ' de ' + state.moves.length + ' golpes disponíveis', false);

        if (!filtered.length) {
            var empty = document.createElement('li');
            empty.className = 'move-modal-empty';
            empty.textContent = 'Nenhum golpe corresponde à busca.';
            listEl.appendChild(empty);
            return;
        }

        filtered.forEach(function (move) {
            var li = document.createElement('li');
            li.className = 'move-modal-item';
            li.setAttribute('role', 'button');
            li.tabIndex = 0;
            li.setAttribute('data-move-id', String(move.id));

            var typeColor = move.type ? 'var(--type-' + String(move.type).toLowerCase() + ')' : 'inherit';
            var power = (move.power != null) ? move.power : '-';
            var accuracy = (move.accuracy != null) ? (move.accuracy + '%') : '-';

            li.innerHTML = '' +
                '<span class="move-modal-type" style="color:' + typeColor + '">' + (move.type ? escapeHtml(String(move.type).toUpperCase()) : '??') + '</span>' +
                '<span class="move-modal-name">' + escapeHtml(move.display_name || move.name || 'Golpe') + '</span>' +
                '<span class="move-modal-meta">' + escapeHtml(move.damage_class || '') +
                    ' · Pwr ' + power + ' · Acc ' + accuracy + '</span>';

            li.addEventListener('click', function () { chooseMove(move); });
            li.addEventListener('keydown', function (event) {
                if (event.key === 'Enter' || event.key === ' ' || event.key === 'Spacebar') {
                    event.preventDefault();
                    chooseMove(move);
                }
            });

            listEl.appendChild(li);
        });
    }

    function loadPool(card) {
        var teamId = card ? card.getAttribute('data-team-id') : null;
        var name = (card && card.getAttribute('data-pokemon-name')) || 'seu Pokémon';
        var cacheKey = teamId || ('pokemon:' + ((card && card.getAttribute('data-pokemon-id')) || name));

        if (poolCache[cacheKey]) {
            state.moves = poolCache[cacheKey];
            renderPool();
            return;
        }

        setStatus('Carregando golpes de ' + name + '...', false);

        function applyPool(data) {
            state.moves = normalizeMoves(data);
            poolCache[cacheKey] = state.moves;
            renderPool();
        }

        function fail(err) {
            setStatus('Erro ao carregar golpes: ' + err.message, true);
        }

        var primaryUrl = teamId ? movesUrl(teamId) : null;
        var fallbackUrl = pokemonMovesUrl(card);

        function tryFallback(primaryErr) {
            if (!fallbackUrl || fallbackUrl === primaryUrl) {
                fail(primaryErr);
                return;
            }
            fetchJson(fallbackUrl).then(applyPool).catch(fail);
        }

        if (!primaryUrl) {
            tryFallback(new Error('ID do time indisponível. Recarregue a página.'));
            return;
        }

        fetchJson(primaryUrl).then(applyPool).catch(tryFallback);
    }

    function chooseMove(move) {
        if (!move || move.id == null || !state.card) return;
        if (!state.teamId) {
            setStatus('Não foi possível identificar este Pokémon no time.', true);
            return;
        }

        var card = state.card;
        var slot = state.slot;
        var arr = readSlots(card);

        for (var i = 0; i < arr.length; i++) {
            if (i !== slot && arr[i] === move.id) {
                setStatus('Esse golpe já está no slot ' + (i + 1) + '.', true);
                return;
            }
        }

        arr[slot] = move.id;

        setStatus('Salvando golpe...', false);

        fetch(movesUrl(state.teamId), {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
            body: JSON.stringify({ moves: arr })
        })
            .then(function (res) {
                return res.json().catch(function () { return {}; }).then(function (data) {
                    if (!res.ok || !data.success) {
                        throw new Error(data.message || 'Não foi possível salvar o golpe.');
                    }
                    return data;
                });
            })
            .then(function (data) {
                applySlots(card, data.saved_moves || []);
                closeModal();
            })
            .catch(function (err) {
                setStatus('Erro ao salvar: ' + err.message, true);
            });
    }

    function openModal(card, slot) {
        if (!card) return;
        state.card = card;
        state.teamId = card.getAttribute('data-team-id');
        state.slot = (slot >= 0 && slot < 4) ? slot : 0;
        state.lastFocus = document.activeElement;

        var name = card.getAttribute('data-pokemon-name') || 'seu Pokémon';
        titleEl.textContent = 'Golpes de ' + name;
        filterEl.value = '';
        listEl.innerHTML = '';
        setStatus('Carregando golpes...', false);

        modal.hidden = false;
        document.body.classList.add('move-modal-open');
        window.requestAnimationFrame(function () { filterEl.focus(); });

        filterEl.oninput = renderPool;
        loadPool(card);
    }

    function closeModal() {
        if (modal.hidden) return;
        modal.hidden = true;
        document.body.classList.remove('move-modal-open');
        filterEl.oninput = null;
        state.card = null;
        if (state.lastFocus && typeof state.lastFocus.focus === 'function') {
            state.lastFocus.focus();
        }
        state.lastFocus = null;
    }

    document.addEventListener('click', function (event) {
        var searchBtn = event.target.closest('.moves-search');
        if (searchBtn) {
            var searchCard = searchBtn.closest('.team-card');
            if (searchCard) openModal(searchCard, firstEmptySlot(searchCard));
            return;
        }

        var slotBtn = event.target.closest('.move-select-btn, .move-replace-btn');
        if (slotBtn) {
            var slotCard = slotBtn.closest('.team-card');
            var slot = parseInt(slotBtn.getAttribute('data-slot'), 10);
            if (slotCard) openModal(slotCard, isNaN(slot) ? 0 : slot);
            return;
        }

        if (event.target.closest('[data-modal-close]')) {
            closeModal();
        }
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && !modal.hidden) {
            closeModal();
        }
    });
})();
