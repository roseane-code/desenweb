/**
 * Motor de Internacionalização Avançado (i18n) - PC do Treinador
 */

// 1. Dicionário Mestre Bidirecional (PT, EN e ES)
const I18N_ENTRIES = [
    // --- BARRA LATERAL E NAVEGAÇÃO ---
    { pt: "PC do Treinador", en: "Trainer's PC", es: "PC del Entrenador" },
    { pt: "Treinador", en: "Trainer", es: "Entrenador" },
    { pt: "Pokédex", en: "Pokédex", es: "Pokédex" },
    { pt: "Calculadora de Tipos", en: "Type Calculator", es: "Calculadora de Tipos" },
    { pt: "Montador de Times", en: "Team Builder", es: "Creador de Equipos" },
    { pt: "Avaliador de Times", en: "Team Evaluator", es: "Evaluador de Equipos" },
    { pt: "Meu Time", en: "My Team", es: "Mi Equipo" },
    { pt: "Tema escuro", en: "Dark theme", es: "Tema oscuro" },
    { pt: "Tema claro", en: "Light theme", es: "Tema claro" },
    { pt: "Ativar tema escuro", en: "Enable dark theme", es: "Activar tema oscuro" },
    { pt: "Ativar tema claro", en: "Enable light theme", es: "Activar tema claro" },
    { pt: "Sair da conta", en: "Log out", es: "Cerrar sesión" },
    { pt: "Pular para o conteúdo", en: "Skip to content", es: "Saltar al contenido" },
    { pt: "Dados via PokéAPI · Python + Flask", en: "Data via PokéAPI · Python + Flask", es: "Datos vía PokéAPI · Python + Flask" },
    { pt: "Dados via PokéAPI", en: "Data via PokéAPI", es: "Datos vía PokéAPI" },
    { pt: "Criado por", en: "Created by", es: "Creado por" },

    // --- RODAPÉ ---
    { pt: "Aplicação web para gerenciamento de equipes Pokémon", en: "Web application for managing Pokémon teams", es: "Aplicación web para gestionar equipos Pokémon" },
    { pt: "Desenvolvido por", en: "Developed by", es: "Desarrollado por" },
    { pt: "Desenvolvedora", en: "Developer", es: "Desarrolladora" },
    { pt: "E-mail", en: "Email", es: "Correo" },
    { pt: "Links de contato das desenvolvedoras", en: "Developer contact links", es: "Enlaces de contacto de las desarrolladoras" },

    // --- FORMULÁRIOS E BOTÕES DO BUILDER ---
    { pt: "Posições travadas", en: "Locked positions", es: "Posiciones bloqueadas" },
    { pt: "Filtro por tipo", en: "Filter by type", es: "Filtro por tipo" },
    { pt: "(opcional)", en: "(optional)", es: "(opcional)" },
    { pt: "Montar time", en: "Build team", es: "Crear equipo" },
    { pt: "Time montado", en: "Team built", es: "Equipo creado" },
    { pt: "membros", en: "members", es: "miembros" },
    { pt: "Relatório do time", en: "Team report", es: "Informe del equipo" },
    { pt: "Pontuação", en: "Score", es: "Puntuación" },
    { pt: "Tipos cobertos", en: "Types covered", es: "Tipos cubiertos" },
    { pt: "Fraquezas compartilhadas", en: "Shared weaknesses", es: "Debilidades compartidas" },
    { pt: "Tanque médio", en: "Average tank", es: "Tanque promedio" },
    { pt: "Resistências em comum", en: "Common resistances", es: "Resistencias en común" },

    // --- FILTROS E GERAIS ---
    { pt: "Todos", en: "All", es: "Todos" },
    { pt: "Todos os tipos", en: "All types", es: "Todos los tipos" },
    { pt: "Selecione", en: "Select", es: "Seleccione" },
    { pt: "Selecione um tipo", en: "Select a type", es: "Seleccione un tipo" },
    { pt: "Nenhum", en: "None", es: "Ninguno" },
    { pt: "Buscar", en: "Search", es: "Buscar" },
    { pt: "Pesquisar", en: "Search", es: "Buscar" },
    { pt: "Buscar Pokémon", en: "Search Pokémon", es: "Buscar Pokémon" },
    { pt: "Digite o nome ou ID...", en: "Type name or ID...", es: "Ingrese nombre o ID..." },
    { pt: "Digite o nome do Pokémon", en: "Type Pokémon name", es: "Ingrese nombre del Pokémon" },

    // --- ATRIBUTOS E DETALHES ---
    { pt: "Estatísticas", en: "Stats", es: "Estadísticas" },
    { pt: "Status", en: "Stats", es: "Estadísticas" },
    { pt: "Atributos", en: "Attributes", es: "Atributos" },
    { pt: "Altura", en: "Height", es: "Altura" },
    { pt: "Peso", en: "Weight", es: "Peso" },
    { pt: "Habilidades", en: "Abilities", es: "Habilidades" },
    { pt: "Tipos", en: "Types", es: "Tipos" },
    { pt: "Pontos de Vida", en: "HP", es: "Puntos de Salud" },
    { pt: "HP", en: "HP", es: "PS" },
    { pt: "Ataque", en: "Attack", es: "Ataque" },
    { pt: "Defesa", en: "Defense", es: "Defensa" },
    { pt: "Ataque Especial", en: "Sp. Attack", es: "Ataque Especial" },
    { pt: "Defesa Especial", en: "Sp. Defense", es: "Defensa Especial" },
    { pt: "Atq. Esp.", en: "Sp. Atk", es: "Atq. Esp." },
    { pt: "Def. Esp.", en: "Sp. Def", es: "Def. Esp." },
    { pt: "Velocidade", en: "Speed", es: "Velocidad" },
    { pt: "Total", en: "Total", es: "Total" },
    { pt: "Adicionar ao Time", en: "Add to Team", es: "Añadir al Equipo" },
    { pt: "Remover do Time", en: "Remove from Team", es: "Eliminar del Equipo" },
    { pt: "Remover", en: "Remove", es: "Eliminar" },
    { pt: "Limpar Time", en: "Clear Team", es: "Limpiar Equipo" },
    { pt: "Limpar", en: "Clear", es: "Limpiar" },
    { pt: "Ver detalhes", en: "View details", es: "Ver detalles" },
    { pt: "Carregando...", en: "Loading...", es: "Cargando..." },
    { pt: "Nenhum Pokémon encontrado", en: "No Pokémon found", es: "Ningún Pokémon encontrado" },

    // --- CALCULADORA E AVALIADOR ---
    { pt: "Tipo Atacante", en: "Attacking Type", es: "Tipo Atacante" },
    { pt: "Tipos Defensores", en: "Defending Types", es: "Tipos Defensores" },
    { pt: "Defensor 1", en: "Defender 1", es: "Defensor 1" },
    { pt: "Defensor 2", en: "Defender 2", es: "Defensor 2" },
    { pt: "Calcular", en: "Calculate", es: "Calcular" },
    { pt: "Calcular Efetividade", en: "Calculate Effectiveness", es: "Calcular Efectividad" },
    { pt: "Multiplicador", en: "Multiplier", es: "Multiplicador" },
    { pt: "Super Efetivo", en: "Super Effective", es: "Súper Efectivo" },
    { pt: "Pouco Efetivo", en: "Not Very Effective", es: "Poco Efectivo" },
    { pt: "Sem Efeito", en: "No Effect", es: "Sin Efecto" },
    { pt: "Imune", en: "Immune", es: "Inmune" },
    { pt: "Fraquezas", en: "Weaknesses", es: "Debilidades" },
    { pt: "Resistências", en: "Resistances", es: "Resistencias" },
    { pt: "Imunidades", en: "Immunities", es: "Inmunidades" },
    { pt: "Sinergia", en: "Synergy", es: "Sinergia" },
    { pt: "Cobertura", en: "Coverage", es: "Cobertura" },
    { pt: "Índice de Tanque", en: "Tank Index", es: "Índice de Tanque" },
    { pt: "Nenhum Pokémon no time ainda.", en: "No Pokémon in the team yet.", es: "Aún no hay Pokémon en el equipo." },

    // --- 18 TIPOS POKÉMON ---
    { pt: "Normal", en: "Normal", es: "Normal" },
    { pt: "Fogo", en: "Fire", es: "Fuego" },
    { pt: "Água", en: "Water", es: "Agua" },
    { pt: "Grama", en: "Grass", es: "Planta" },
    { pt: "Elétrico", en: "Electric", es: "Eléctrico" },
    { pt: "Gelo", en: "Ice", es: "Hielo" },
    { pt: "Lutador", en: "Fighting", es: "Lucha" },
    { pt: "Veneno", en: "Poison", es: "Veneno" },
    { pt: "Terra", en: "Ground", es: "Tierra" },
    { pt: "Voador", en: "Flying", es: "Volador" },
    { pt: "Psíquico", en: "Psychic", es: "Psíquico" },
    { pt: "Inseto", en: "Bug", es: "Bicho" },
    { pt: "Pedra", en: "Rock", es: "Roca" },
    { pt: "Fantasma", en: "Ghost", es: "Fantasma" },
    { pt: "Dragão", en: "Dragon", es: "Dragón" },
    { pt: "Sombrio", en: "Dark", es: "Siniestro" },
    { pt: "Aço", en: "Steel", es: "Acero" },
    { pt: "Fada", en: "Fairy", es: "Hada" }
];

// 2. Normalizador de Strings
function cleanKey(str) {
    return (str || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .replace(/[:.!?]+$/, "")
        .replace(/\s+/g, " ")
        .toLowerCase()
        .trim();
}

// 3. Monta o Mapa Bidirecional
const LOOKUP_MAP = {};
I18N_ENTRIES.forEach(function (entry) {
    if (entry.pt) LOOKUP_MAP[cleanKey(entry.pt)] = entry;
    if (entry.en) LOOKUP_MAP[cleanKey(entry.en)] = entry;
    if (entry.es) LOOKUP_MAP[cleanKey(entry.es)] = entry;
});

// 4. Tradução Direta da Barra Lateral (Baseada em Rotas)
function translateSidebar(lang) {
    const navRoutes = {
        'pokedex': { pt: 'Pokédex', en: 'Pokédex', es: 'Pokédex' },
        'calculator': { pt: 'Calculadora de Tipos', en: 'Type Calculator', es: 'Calculadora de Tipos' },
        'builder': { pt: 'Montador de Times', en: 'Team Builder', es: 'Creador de Equipos' },
        'evaluator': { pt: 'Avaliador de Times', en: 'Team Evaluator', es: 'Evaluador de Equipos' },
        'my_team': { pt: 'Meu Time', en: 'My Team', es: 'Mi Equipo' }
    };

    document.querySelectorAll('.sidebar-nav a').forEach(function (link) {
        const href = link.getAttribute('href') || '';
        for (let route in navRoutes) {
            if (href.includes(route)) {
                const span = link.querySelector('span');
                if (span) span.textContent = navRoutes[route][lang];
                break;
            }
        }
    });

    const userLabel = document.querySelector('.user-label');
    if (userLabel) userLabel.textContent = { pt: "Treinador", en: "Trainer", es: "Entrenador" }[lang];

    const themeLabel = document.querySelector('.theme-label');
    if (themeLabel) {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        themeLabel.textContent = isDark 
            ? { pt: "Tema claro", en: "Light theme", es: "Tema claro" }[lang]
            : { pt: "Tema escuro", en: "Dark theme", es: "Tema oscuro" }[lang];
    }

    const logoutLink = document.querySelector('.sidebar-logout');
    if (logoutLink) {
        const svg = logoutLink.querySelector('svg');
        logoutLink.textContent = "";
        if (svg) logoutLink.appendChild(svg);
        logoutLink.append(" " + { pt: "Sair da conta", en: "Log out", es: "Cerrar sesión" }[lang]);
    }
}

// 5. Tradução do Rodapé (cargo, conectivo e aria-labels dinâmicos)
function translateFooter(lang) {
    const footer = document.querySelector('.site-footer');
    if (!footer) return;

    const roleLabel = { pt: "Desenvolvedora", en: "Developer", es: "Desarrolladora" }[lang];
    const ampLabel = { pt: "e", en: "and", es: "y" }[lang];
    const contactLabels = {
        github: {
            pt: "Abrir GitHub de {name}",
            en: "Open {name}'s GitHub",
            es: "Abrir GitHub de {name}"
        },
        linkedin: {
            pt: "Abrir LinkedIn de {name}",
            en: "Open {name}'s LinkedIn",
            es: "Abrir LinkedIn de {name}"
        },
        email: {
            pt: "Enviar e-mail para {name}",
            en: "Send an email to {name}",
            es: "Enviar correo a {name}"
        }
    };

    footer.querySelectorAll('.footer-dev').forEach(function (card) {
        const name = card.getAttribute('data-name') || '';
        const role = card.querySelector('.footer-dev__role');
        if (role) role.textContent = roleLabel;

        card.querySelectorAll('[data-contact]').forEach(function (link) {
            const type = link.getAttribute('data-contact');
            const template = contactLabels[type] && contactLabels[type][lang];
            if (template) link.setAttribute('aria-label', template.replace('{name}', name));
        });
    });

    const amp = footer.querySelector('.site-footer__amp');
    if (amp) amp.textContent = ampLabel;

    const contactsNav = footer.querySelector('.site-footer__contacts');
    if (contactsNav) {
        contactsNav.setAttribute('aria-label', {
            pt: "Links de contato das desenvolvedoras",
            en: "Developer contact links",
            es: "Enlaces de contacto de las desarrolladoras"
        }[lang]);
    }
}

// 6. TRADUÇÃO EXCLUSIVA E SEPARADA DO SUBTÍTULO PRINCIPAL (.page-header p)
function translatePageSubtitle(lang) {
    const headerP = document.querySelector('.page-header p');
    if (!headerP) return;

    const path = window.location.pathname;
    const txt = cleanKey(headerP.textContent);

    // Se estiver no Montador de Times (Builder)
    if (path.includes('builder') || txt.includes('algoritmo guloso') || txt.includes('greedy algorithm') || txt.includes('algoritmo voraz')) {
        headerP.textContent = {
            pt: "Monte um time otimizado com o algoritmo guloso ou defina posições travadas.",
            en: "Build an optimized team with the greedy algorithm or set locked positions.",
            es: "Crea un equipo optimizado con el algoritmo voraz o define posiciones bloqueadas."
        }[lang];
        return;
    }

    // Se estiver na Pokédex
    if (path.includes('pokedex') || txt.includes('pokeapi') || txt.includes('detalhados')) {
        headerP.textContent = {
            pt: "Busque Pokémon por nome ou número com dados detalhados da PokéAPI.",
            en: "Search Pokémon by name or number with detailed data from PokéAPI.",
            es: "Busca Pokémon por nombre o número con datos detallados de PokéAPI."
        }[lang];
        return;
    }

    // Se estiver na Calculadora
    if (path.includes('calculator') || txt.includes('multiplicador') || txt.includes('damage multiplier')) {
        headerP.textContent = {
            pt: "Calcule o multiplicador de dano entre tipos atacantes e defensores.",
            en: "Calculate damage multiplier between attacking and defending types.",
            es: "Calcula el multiplicador de daño entre tipos atacantes y defensores."
        }[lang];
        return;
    }

    // Se estiver no Avaliador
    if (path.includes('evaluator') || txt.includes('cobertura') || txt.includes('offensive coverage')) {
        headerP.textContent = {
            pt: "Analise a cobertura defensiva, ofensiva e sinergia da sua equipe.",
            en: "Analyze defensive, offensive coverage, and synergy of your team.",
            es: "Analiza la cobertura defensiva, ofensiva y sinergia de tu equipo."
        }[lang];
        return;
    }

    // Se estiver no Meu Time
    if (path.includes('my_team') || txt.includes('time de ate 6') || txt.includes('team of up to 6')) {
        headerP.textContent = {
            pt: "Gerencie seu time de até 6 Pokémon com dados salvos na sua conta.",
            en: "Manage your team of up to 6 Pokémon saved in your account.",
            es: "Administra tu equipo de hasta 6 Pokémon guardados en tu cuenta."
        }[lang];
        return;
    }
}

// 7. Tradução dos Textos Internos do Formulário do Builder
function translateBuilderDetails(lang) {
    if (!window.location.pathname.includes('builder')) return;

    document.querySelectorAll('.pos-filter p, .type-filter p').forEach(function (p) {
        const txt = cleanKey(p.textContent);
        if (txt.includes('devem estar no time') || txt.includes('must be on the team') || txt.includes('deben estar en el equipo')) {
            p.innerHTML = {
                pt: 'Defina Pokémon que <strong>devem</strong> estar no time. O algoritmo completará as vagas restantes.',
                en: 'Set Pokémon that <strong>must</strong> be on the team. The algorithm will complete remaining slots.',
                es: 'Define Pokémon que <strong>deben</strong> estar en el equipo. El algoritmo completará los espacios restantes.'
            }[lang];
        } else if (txt.includes('restrinja os candidatos') || txt.includes('restrict candidates') || txt.includes('restringe los candidatos')) {
            p.textContent = {
                pt: 'Restrinja os candidatos aos tipos selecionados.',
                en: 'Restrict candidates to selected types.',
                es: 'Restringe los candidatos a los tipos seleccionados.'
            }[lang];
        }
    });
}

// 8. Tradutor Geral de Nós (Cards, Inputs e Labels)
function translateGeneral(node, lang) {
    if (node.nodeType === Node.TEXT_NODE) {
        // NÃO toca no subtítulo principal para não sobrescrever a tradução direta
        if (node.parentElement && node.parentElement.closest('.page-header p')) return;

        const raw = node.nodeValue;
        const trimmed = raw.trim();
        if (!trimmed) return;

        const key = cleanKey(trimmed);
        if (LOOKUP_MAP[key] && LOOKUP_MAP[key][lang]) {
            const translated = LOOKUP_MAP[key][lang];
            const punct = trimmed.endsWith(":") ? ":" : "";
            const lead = raw.match(/^\s*/)[0];
            const trail = raw.match(/\s*$/)[0];
            node.nodeValue = lead + translated + punct + trail;
        }
    } else if (node.nodeType === Node.ELEMENT_NODE) {
        const tag = node.tagName.toLowerCase();
        if (['script', 'style', 'svg', 'symbol', 'use'].includes(tag)) return;

        if (tag === 'select') {
            Array.from(node.options).forEach(function (opt) {
                const optKey = cleanKey(opt.text);
                if (LOOKUP_MAP[optKey] && LOOKUP_MAP[optKey][lang]) {
                    opt.text = LOOKUP_MAP[optKey][lang];
                }
            });
        }

        if (node.placeholder) {
            const pKey = cleanKey(node.placeholder);
            if (LOOKUP_MAP[pKey] && LOOKUP_MAP[pKey][lang]) {
                node.placeholder = LOOKUP_MAP[pKey][lang];
            }
        }

        ['aria-label', 'title'].forEach(function (attr) {
            if (!node.hasAttribute(attr)) return;
            const attrKey = cleanKey(node.getAttribute(attr));
            if (LOOKUP_MAP[attrKey] && LOOKUP_MAP[attrKey][lang]) {
                node.setAttribute(attr, LOOKUP_MAP[attrKey][lang]);
            }
        });

        for (let child of node.childNodes) {
            translateGeneral(child, lang);
        }
    }
}

// 9. Função Central de Troca de Idioma
function setLanguage(lang) {
    if (!['pt', 'en', 'es'].includes(lang)) lang = 'pt';
    localStorage.setItem('kit-pokemon-lang', lang);

    document.querySelectorAll('.top-lang-picker button').forEach(function (btn) {
        const bLang = btn.getAttribute('data-lang') || btn.textContent.toLowerCase().trim();
        btn.classList.toggle('active', bLang === lang);
    });

    // 1º Traduz a Barra Lateral (direto pelos links)
    translateSidebar(lang);

    // 2º TRADUZ O SUBTÍTULO PRINCIPAL (.page-header p de forma isolada)
    translatePageSubtitle(lang);

    // 3º Traduz as descrições dos blocos do Montador
    translateBuilderDetails(lang);

    // 4º Traduz os demais textos da página
    translateGeneral(document.body, lang);

    // 5º Traduz o rodapé e seus aria-labels dinâmicos
    translateFooter(lang);
}

window.setLang = setLanguage;
window.setLanguage = setLanguage;

// 10. Inicialização Automática e Observador
document.addEventListener('DOMContentLoaded', function () {
    const savedLang = localStorage.getItem('kit-pokemon-lang') || 'pt';
    setLanguage(savedLang);

    const observer = new MutationObserver(function () {
        const currentLang = localStorage.getItem('kit-pokemon-lang') || 'pt';
        observer.disconnect();
        translateSidebar(currentLang);
        translatePageSubtitle(currentLang);
        translateBuilderDetails(currentLang);
        translateGeneral(document.body, currentLang);
        translateFooter(currentLang);
        observer.observe(document.body, { childList: true, subtree: true });
    });

    observer.observe(document.body, { childList: true, subtree: true });
});