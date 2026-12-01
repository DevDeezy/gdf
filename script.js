(function () {
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  var header = document.querySelector(".site-header");
  var year = document.getElementById("year");
  var months = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"];
  var positionOrder = [
    { key: "Guarda-redes", title: "Guarda-redes", label: "Guarda-redes" },
    { key: "Defesa", title: "Defesas", label: "Defesa" },
    { key: "Medio", title: "Médios", label: "Médio" },
    { key: "Avancado", title: "Avançados", label: "Avançado" }
  ];

  if (year) {
    year.textContent = String(new Date().getFullYear());
  }

  function setMenu(open) {
    if (!toggle || !nav) return;
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      setMenu(toggle.getAttribute("aria-expanded") !== "true");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) setMenu(false);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key !== "Escape" || !nav.classList.contains("is-open")) return;
      setMenu(false);
      toggle.focus();
    });

    document.addEventListener("click", function (event) {
      if (!header || header.contains(event.target)) return;
      setMenu(false);
    });
  }

  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 4);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  var links = Array.prototype.slice.call(document.querySelectorAll('#site-nav a[href^="#"]'));
  var sections = links.map(function (link) {
    return document.querySelector(link.getAttribute("href"));
  }).filter(Boolean);

  if ("IntersectionObserver" in window && sections.length) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (link) {
          link.removeAttribute("aria-current");
        });
        var current = document.querySelector('#site-nav a[href="#' + entry.target.id + '"]');
        if (current) current.setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-40% 0px -50% 0px", threshold: 0.01 });

    sections.forEach(function (section) {
      observer.observe(section);
    });
  }

  function esc(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function isClubName(name) {
    return name === "GD Freixianda";
  }

  function isClubSide(name, logo) {
    return isClubName(name) || logo === "gd-freixianda.png";
  }

  function formatDate(iso) {
    var parts = String(iso).split("-");
    if (parts.length !== 3) return iso;
    var month = months[Number(parts[1]) - 1] || parts[1];
    return Number(parts[2]) + " " + month + " " + parts[0];
  }

  function formatGd(value) {
    var number = Number(value);
    if (number > 0) return "+" + number;
    return String(number);
  }

  function logoImg(file, name) {
    return '<img class="team-crest" src="assets/logos/' + esc(file) + '" alt="" width="50" height="50">';
  }

  function renderStandings(rows) {
    var board = document.getElementById("standings-board");
    var note = document.getElementById("standings-note");
    if (!board) return;
    var club = null;
    rows.forEach(function (row) {
      if (isClubName(row.team)) club = row;
    });
    if (note && club) {
      var ptsWord = Number(club.Pts) === 1 ? "ponto" : "pontos";
      var gamesWord = Number(club.P) === 1 ? "jogo" : "jogos";
      note.textContent = "Época 25/26. O GD Freixianda está no " + club.pos + ".º lugar do Grupo A, com " + club.Pts + " " + ptsWord + " em " + club.P + " " + gamesWord + ".";
    }
    var body = rows.map(function (row) {
      var gd = formatGd(row.GD);
      var gdClass = Number(row.GD) < 0 ? "gd-minus" : "gd-plus";
      var ours = isClubName(row.team) ? " is-club" : "";
      var hidden = ours ? '<span class="visually-hidden">O nosso clube. </span>' : "";
      return '' +
        '<li class="ladder-row' + ours + '">' +
          '<span class="pos"><span class="visually-hidden">Posição </span><span class="pos-badge">' + esc(row.pos) + '</span></span>' +
          '<span class="team-lockup">' + logoImg(row.logo, row.team) +
            '<span class="team-name">' + hidden + esc(row.team) + '</span></span>' +
          '<div class="stat-more">' +
            '<span class="stat"><span class="stat-label">J</span><span class="stat-val">' + esc(row.P) + '</span></span>' +
            '<span class="stat"><span class="stat-label">V</span><span class="stat-val">' + esc(row.W) + '</span></span>' +
            '<span class="stat"><span class="stat-label">E</span><span class="stat-val">' + esc(row.D) + '</span></span>' +
            '<span class="stat"><span class="stat-label">D</span><span class="stat-val">' + esc(row.L) + '</span></span>' +
            '<span class="stat"><span class="stat-label">GM</span><span class="stat-val">' + esc(row.GF) + '</span></span>' +
            '<span class="stat"><span class="stat-label">GS</span><span class="stat-val">' + esc(row.GA) + '</span></span>' +
            '<span class="stat"><span class="stat-label">DG</span><span class="stat-val ' + gdClass + '">' + esc(gd) + '</span></span>' +
          '</div>' +
          '<span class="stat stat-pts"><span class="stat-label">Pts</span><span class="stat-val">' + esc(row.Pts) + '</span></span>' +
        '</li>';
    }).join("");
    board.innerHTML = body;
    board.setAttribute("aria-busy", "false");
  }

  function renderSquad(players) {
    var root = document.getElementById("squad-groups");
    if (!root) return;
    root.innerHTML = positionOrder.map(function (group) {
      var list = players.filter(function (player) {
        return player.position === group.key;
      });
      if (!list.length) return "";
      var cards = list.map(function (player) {
        var number = player.number == null ? "" :
          '<span class="shirt-badge"><span class="visually-hidden">Número </span>' + esc(player.number) + '</span>';
        return '' +
          '<li class="player-card">' +
            '<img src="assets/squad/' + esc(player.photo) + '" alt="Fotografia de ' + esc(player.name) + '" width="80" height="100">' +
            '<div>' +
              number +
              '<p class="player-name">' + esc(player.name) + '</p>' +
              '<p class="player-role">' + esc(group.label) + '</p>' +
            '</div>' +
          '</li>';
      }).join("");
      return '' +
        '<div class="squad-group">' +
          '<h3>' + esc(group.title) + '</h3>' +
          '<ul class="player-grid">' + cards + '</ul>' +
        '</div>';
    }).join("");
    root.querySelectorAll(".player-card img").forEach(function (img) {
      img.addEventListener("error", function () {
        var name = (img.getAttribute("alt") || "").replace(/^Fotografia de /, "");
        var initials = name.split(/\s+/).filter(Boolean).slice(0, 2).map(function (part) {
          return part.charAt(0);
        }).join("").toUpperCase();
        var fallback = document.createElement("span");
        fallback.className = "player-fallback";
        fallback.setAttribute("role", "img");
        fallback.setAttribute("aria-label", name);
        fallback.textContent = initials || "?";
        img.replaceWith(fallback);
      });
    });
    root.setAttribute("aria-busy", "false");
  }

  function side(name, logo, away) {
    var mark = isClubSide(name, logo) ? " is-us" : "";
    var crest = logoImg(logo, name);
    var label = '<span class="side-name' + mark + '">' + esc(name) + '</span>';
    return '<span class="side' + (away ? " side-away" : "") + '">' +
      (away ? label + crest : crest + label) +
      '</span>';
  }

  function renderPlayed(matches) {
    var root = document.getElementById("played-list");
    if (!root) return;
    var ordered = matches.slice().sort(function (a, b) {
      if (a.date === b.date) return 0;
      return a.date < b.date ? 1 : -1;
    });
    if (!ordered.length) {
      root.innerHTML = '<p class="intro">Sem jogos desta equipa.</p>';
      root.setAttribute("aria-busy", "false");
      return;
    }
    root.innerHTML = ordered.map(function (match) {
      var ours = isClubSide(match.home, match.home_logo) || isClubSide(match.away, match.away_logo);
      var score = String(match.score).replace("-", "–");
      return '' +
        '<article class="fixture-card' + (ours ? " is-club" : "") + '">' +
          '<p class="fixture-date"><time datetime="' + esc(match.date) + '">' + esc(formatDate(match.date)) + '</time></p>' +
          '<div class="fixture-sides">' +
            side(match.home, match.home_logo, false) +
            '<span class="fixture-score">' + esc(score) + '</span>' +
            side(match.away, match.away_logo, true) +
          '</div>' +
        '</article>';
    }).join("");
    root.setAttribute("aria-busy", "false");
  }

  function renderUpcoming(matches, updateNext) {
    var root = document.getElementById("upcoming-list");
    var next = document.getElementById("next-match");
    if (root) {
      if (!matches.length) {
        root.innerHTML = '<p class="intro">Sem jogos desta equipa.</p>';
        root.setAttribute("aria-busy", "false");
      } else {
      root.innerHTML = matches.map(function (match) {
        var ours = isClubSide(match.home, match.home_logo) || isClubSide(match.away, match.away_logo);
        return '' +
          '<article class="fixture-card' + (ours ? " is-club" : "") + '">' +
            '<p class="fixture-date"><time datetime="' + esc(match.date) + "T" + esc(match.time) + '">' +
              esc(formatDate(match.date)) + " · " + esc(match.time) + '</time></p>' +
            '<div class="fixture-sides">' +
              side(match.home, match.home_logo, false) +
              '<span class="fixture-kick">–</span>' +
              side(match.away, match.away_logo, true) +
            '</div>' +
          '</article>';
      }).join("");
      root.setAttribute("aria-busy", "false");
      }
    }
    if (updateNext === false || !next) return;
    var clubMatch = matches.filter(function (match) {
      return isClubSide(match.home, match.home_logo) || isClubSide(match.away, match.away_logo);
    })[0];
    if (!clubMatch) {
      next.hidden = true;
      return;
    }
    next.hidden = false;
    next.innerHTML = '' +
      '<div class="next-copy">' +
        '<p class="section-kicker" id="next-heading">Próximo jogo</p>' +
        '<p class="next-when"><time datetime="' + esc(clubMatch.date) + "T" + esc(clubMatch.time) + '">' +
          esc(formatDate(clubMatch.date)) + " · " + esc(clubMatch.time) + '</time></p>' +
        '<p class="next-teams">' + logoImg(clubMatch.home_logo, clubMatch.home) +
          '<span>' + esc(clubMatch.home) + '</span> <span class="vs">contra</span> <span>' + esc(clubMatch.away) + '</span>' +
          logoImg(clubMatch.away_logo, clubMatch.away) + '</p>' +
        '<p class="venue">Liga Futebol INATEL Santarém · Grupo A</p>' +
      '</div>' +
      '<a class="text-link" href="#results">Resultados</a>';
  }

  function fail(message) {
    ["standings-board", "squad-groups", "played-list", "upcoming-list"].forEach(function (id) {
      var node = document.getElementById(id);
      if (node) {
        node.innerHTML = '<p class="intro">' + esc(message) + '</p>';
        node.setAttribute("aria-busy", "false");
      }
    });
  }

  var teamAliases = {
    "GD Freixianda": ["GD Freixianda"],
    "GDC Seica": ["GDC Seica", "Seiça"],
    "ACDR Lobos de Carvalhal": ["ACDR Lobos de Carvalhal", "Lobos do Carvalhal"],
    "Vilarregense FC": ["Vilarregense FC"],
    "GDR Sabacheira": ["GDR Sabacheira", "Sabacheira"]
  };

  function matchInvolves(match, team) {
    if (team === "all") return true;
    var names = teamAliases[team] || [team];
    return names.indexOf(match.home) !== -1 || names.indexOf(match.away) !== -1;
  }

  try {
    var group = JSON.parse(document.getElementById("group-data").textContent);
    var matches = JSON.parse(document.getElementById("matches-data").textContent);
    var playedAll = matches.played || [];
    var upcomingAll = matches.upcoming || [];
    renderStandings(group.standings || []);
    renderSquad(group.players || []);
    renderPlayed(playedAll);
    renderUpcoming(upcomingAll);

    var teamButtons = document.querySelectorAll(".filters [data-team]");
    teamButtons.forEach(function (button) {
      button.addEventListener("click", function () {
        var team = button.getAttribute("data-team");
        teamButtons.forEach(function (other) {
          other.setAttribute("aria-pressed", other === button ? "true" : "false");
        });
        renderPlayed(playedAll.filter(function (match) { return matchInvolves(match, team); }));
        renderUpcoming(upcomingAll.filter(function (match) { return matchInvolves(match, team); }), false);
      });
    });
  } catch (e) {
    fail("Não foi possível carregar os dados do Grupo A.");
  }
})();
