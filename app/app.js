(() => {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const ESTADO_INICIAL = {
    ano: "ALL",
    uf: "ALL",
    mun: "ALL",
    fin: "ALL",
    porte: "ALL",
    seg: "ALL",
    regra: 0,
    excluirParciais: false,
  };

  const REGRAS_DIDATICAS = {
    0: {
      rotulo: "Recente · 3 anos ≥ 1 km² (Principal)",
      curto: "Recente · 3 anos ≥ 1 km²",
      explicacao:
        "Marca como exposto o município com pelo menos 1 km² de perda florestal somada nos 3 anos anteriores ao contrato. Teste Intenso (≥ 10 km²) para ver maior contraste no mapa.",
    },
    1: {
      rotulo: "Intenso · 3 anos ≥ 10 km²",
      curto: "Intenso · 3 anos ≥ 10 km²",
      explicacao:
        "Marca como exposto apenas o município com 10 km² ou mais de perda florestal somada nos 3 anos anteriores ao contrato, destacando áreas de pressão mais intensa.",
    },
    2: {
      rotulo: "No ano · mesmo ano ≥ 1 km²",
      curto: "No ano · mesmo ano ≥ 1 km²",
      explicacao:
        "Marca como exposto o município com pelo menos 1 km² de perda florestal registrada no mesmo ano em que o contrato foi firmado.",
    },
    3: {
      rotulo: "No ano intenso · mesmo ano ≥ 10 km²",
      curto: "No ano intenso · mesmo ano ≥ 10 km²",
      explicacao:
        "Regra mais estrita: marca como exposto apenas o município com 10 km² ou mais de perda florestal registrada no mesmo ano do contrato.",
    },
  };

  const SEGMENTOS_TITLE_CASE = {
    "BANCO PÚBLICO": "Banco Público",
    "BANCO PRIVADO": "Banco Privado",
    "COOPERATIVA DE CRÉDITO": "Cooperativa de Crédito",
    "BANCO COOPERATIVO": "Banco Cooperativo",
    "SOCIEDADE DE CRÉDITO, FINANCIAMENTO E INVESTIMENTO":
      "Sociedade de Crédito, Financiamento e Investimento",
    "BANCO DE DESENVOLVIMENTO E AGÊNCIA DE FOMENTO":
      "Banco de Desenvolvimento e Agência de Fomento",
  };

  let state = { ...ESTADO_INICIAL };
  let dados = null;
  let geojson = null;
  let munAnoGrade = [];
  let anoMin = 2013;
  let anoMax = 2023;
  let totalAnos = 11;
  let munPaths = [];
  let munByCode = new Map();
  let viewBoxState = { x: 0, y: 0, w: 820, h: 620 };
  const baseViewBox = { x: 0, y: 0, w: 820, h: 620 };

  // ---------- Formatação ----------
  const fmtInt = new Intl.NumberFormat("pt-BR");
  const fmtBRL = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

  function fmtPct(num, den) {
    if (!den) return "0,00%";
    return ((num / den) * 100).toFixed(2).replace(".", ",") + "%";
  }

  function formatarCompactoBRL(centavos) {
    const reais = centavos / 100;
    if (reais >= 1e9) {
      return `R$ ${(reais / 1e9).toFixed(2).replace(".", ",")} bi`;
    }
    if (reais >= 1e6) {
      return `R$ ${(reais / 1e6).toFixed(2).replace(".", ",")} mi`;
    }
    if (reais >= 1e3) {
      return `R$ ${(reais / 1e3).toFixed(1).replace(".", ",")} mil`;
    }
    return fmtBRL.format(reais);
  }

  function formatarCompactoContratos(total) {
    if (total >= 1e6) {
      return `${(total / 1e6).toFixed(2).replace(".", ",")} mi`;
    }
    return fmtInt.format(total);
  }

  function formatarKm2(valor) {
    if (valor === 0) return "0,00 km²";
    if (valor < 0.1) return `${valor.toFixed(4).replace(".", ",")} km²`;
    return `${valor.toFixed(2).replace(".", ",")} km²`;
  }

  function formatarSegmentoIF(texto) {
    const chave = String(texto || "").trim().toUpperCase();
    if (SEGMENTOS_TITLE_CASE[chave]) return SEGMENTOS_TITLE_CASE[chave];
    const minusculas = new Set(["de", "da", "do", "das", "dos", "e"]);
    return chave
      .toLowerCase()
      .split(/\s+/)
      .map((p, idx) =>
        idx > 0 && minusculas.has(p) ? p : p.charAt(0).toUpperCase() + p.slice(1)
      )
      .join(" ");
  }

  function escaparHtml(texto) {
    return String(texto)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  // ---------- Markdown seguro para Aba 2 ----------
  function formatarInlineMd(linhaEscapada) {
    let out = linhaEscapada.replace(
      /!\[([^\]]*)\]\(([^)]+)\)/g,
      (_, alt, src) => `<img src="${src}" alt="${alt}" loading="lazy" />`
    );
    out = out.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, txt, href) => {
      if (/^(https?:\/\/|\.\/|#)/.test(href)) {
        return `<a href="${href}" target="_blank" rel="noopener noreferrer">${txt}</a>`;
      }
      return txt;
    });
    out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
    out = out.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    return out;
  }

  function renderizarMarkdown(mdBruto) {
    const linhas = mdBruto.replace(/\r\n/g, "\n").split("\n");
    const html = [];
    let i = 0;

    const ehSeparadorTabela = (linha) =>
      /^\s*\|?(\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$/.test(linha);

    const dividirCelulas = (linha) =>
      linha
        .trim()
        .replace(/^\|/, "")
        .replace(/\|$/, "")
        .split("|")
        .map((c) => c.trim());

    while (i < linhas.length) {
      const linha = linhas[i];
      const limpa = linha.trim();

      if (!limpa) {
        i += 1;
        continue;
      }
      if (/^---+$/.test(limpa)) {
        html.push("<hr />");
        i += 1;
        continue;
      }
      const hMatch = limpa.match(/^(#{1,3})\s+(.*)$/);
      if (hMatch) {
        const nivel = hMatch[1].length;
        html.push(`<h${nivel}>${formatarInlineMd(escaparHtml(hMatch[2]))}</h${nivel}>`);
        i += 1;
        continue;
      }
      if (limpa.includes("|") && i + 1 < linhas.length && ehSeparadorTabela(linhas[i + 1])) {
        const headers = dividirCelulas(limpa);
        i += 2;
        const rows = [];
        while (i < linhas.length && linhas[i].trim().includes("|")) {
          rows.push(dividirCelulas(linhas[i]));
          i += 1;
        }
        const thead = headers
          .map((h) => `<th>${formatarInlineMd(escaparHtml(h))}</th>`)
          .join("");
        const tbody = rows
          .map(
            (r) =>
              `<tr>${r
                .map((c) => `<td>${formatarInlineMd(escaparHtml(c))}</td>`)
                .join("")}</tr>`
          )
          .join("");
        html.push(
          `<div class="tabela-wrap"><table><thead><tr>${thead}</tr></thead><tbody>${tbody}</tbody></table></div>`
        );
        continue;
      }
      if (/^[*•-]\s+/.test(limpa)) {
        const itens = [];
        while (i < linhas.length && /^[*•-]\s+/.test(linhas[i].trim())) {
          const itemTxt = linhas[i].trim().replace(/^[*•-]\s+/, "");
          itens.push(`<li>${formatarInlineMd(escaparHtml(itemTxt))}</li>`);
          i += 1;
        }
        html.push(`<ul>${itens.join("")}</ul>`);
        continue;
      }
      if (/^\d+\.\s+/.test(limpa)) {
        const itens = [];
        while (i < linhas.length && /^\d+\.\s+/.test(linhas[i].trim())) {
          const itemTxt = linhas[i].trim().replace(/^\d+\.\s+/, "");
          itens.push(`<li>${formatarInlineMd(escaparHtml(itemTxt))}</li>`);
          i += 1;
        }
        html.push(`<ol>${itens.join("")}</ol>`);
        continue;
      }

      const paragrafo = [];
      while (
        i < linhas.length &&
        linhas[i].trim() !== "" &&
        !/^#{1,3}\s+/.test(linhas[i].trim()) &&
        !/^---+$/.test(linhas[i].trim()) &&
        !/^[*•-]\s+/.test(linhas[i].trim()) &&
        !/^\d+\.\s+/.test(linhas[i].trim())
      ) {
        paragrafo.push(linhas[i].trim());
        i += 1;
      }
      html.push(`<p>${formatarInlineMd(escaparHtml(paragrafo.join(" ")))}</p>`);
    }
    return html.join("\n");
  }

  // ---------- Índice e filtros ----------
  function construirIndices() {
    anoMin = dados.meta.ano_min;
    anoMax = dados.meta.ano_max;
    totalAnos = anoMax - anoMin + 1;
    munAnoGrade = new Array(dados.municipios.length * totalAnos).fill(null);

    munByCode = new Map();
    dados.municipios.forEach((m, idx) => {
      munByCode.set(m[0], { idx, id: m[0], nome: m[1], uf: m[2], parcial: m[3] });
    });

    for (const item of dados.mun_ano) {
      const [mIdx, aOff, desmAno, desm3a, bitmask, contratos, ordens, valorCent] = item;
      munAnoGrade[mIdx * totalAnos + aOff] = {
        desmAno,
        desm3a,
        bitmask,
        contratos,
        ordens,
        valorCent,
      };
    }
  }

  function preencherFiltros() {
    const selAno = document.getElementById("filtro-ano");
    selAno.innerHTML = `<option value="ALL">Todos (${anoMin}–${anoMax})</option>`;
    for (let a = anoMin; a <= anoMax; a += 1) {
      selAno.innerHTML += `<option value="${a}">${a}</option>`;
    }

    const selUf = document.getElementById("filtro-uf");
    const ufs = Array.from(new Set(dados.municipios.map((m) => m[2]))).sort();
    selUf.innerHTML = `<option value="ALL">Todas (9 UFs)</option>`;
    for (const uf of ufs) {
      selUf.innerHTML += `<option value="${uf}">${uf}</option>`;
    }

    const selFin = document.getElementById("filtro-finalidade");
    selFin.innerHTML = `<option value="ALL">Todas as finalidades</option>`;
    dados.finalidades.forEach((fin, idx) => {
      selFin.innerHTML += `<option value="${idx}">${escaparHtml(fin)}</option>`;
    });

    const selPorte = document.getElementById("filtro-porte");
    selPorte.innerHTML = `<option value="ALL">Todos os portes</option>`;
    dados.portes.forEach(([cod, nome], idx) => {
      selPorte.innerHTML += `<option value="${idx}">${escaparHtml(nome)} (${escaparHtml(cod)})</option>`;
    });

    const selSeg = document.getElementById("filtro-segmento");
    selSeg.innerHTML = `<option value="ALL">Todas as instituições</option>`;
    dados.segmentos.forEach((seg, idx) => {
      selSeg.innerHTML += `<option value="${idx}">${escaparHtml(formatarSegmentoIF(seg))}</option>`;
    });

    const selRegra = document.getElementById("filtro-regra");
    selRegra.innerHTML = "";
    dados.meta.regras.forEach((r) => {
      const info = REGRAS_DIDATICAS[r.bit] || { rotulo: r.rotulo };
      selRegra.innerHTML += `<option value="${r.bit}">${escaparHtml(info.rotulo)}</option>`;
    });

    atualizarListaMunicipios();
    atualizarExplicacaoRegra();
  }

  function atualizarExplicacaoRegra() {
    const info = REGRAS_DIDATICAS[Number(state.regra)] || REGRAS_DIDATICAS[0];
    document.getElementById("explicacao-regra").textContent = info.explicacao;
  }

  function atualizarListaMunicipios() {
    const selMun = document.getElementById("filtro-municipio");
    const elegiveis = dados.municipios
      .map((m, idx) => ({ idx, id: m[0], nome: m[1], uf: m[2], parcial: m[3] }))
      .filter((m) => (state.uf === "ALL" || m.uf === state.uf) && (!state.excluirParciais || m.parcial === 0))
      .sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR") || a.uf.localeCompare(b.uf));

    if (state.mun !== "ALL" && !elegiveis.some((m) => m.id === state.mun)) {
      state.mun = "ALL";
    }

    const opcoes = [`<option value="ALL">Todos (${elegiveis.length} mun.)</option>`];
    for (const m of elegiveis) {
      const marca = m.parcial ? " [Parcial]" : "";
      opcoes.push(`<option value="${m.id}">${escaparHtml(m.nome)} (${m.uf})${marca}</option>`);
    }
    selMun.innerHTML = opcoes.join("");
    selMun.value = state.mun;
  }

  // ---------- Mapa SVG ----------
  function construirMapa() {
    const svg = document.getElementById("mapa-svg");
    svg.innerHTML = "";

    let minLon = Infinity;
    let maxLon = -Infinity;
    let minLat = Infinity;
    let maxLat = -Infinity;

    const visitarCoords = (coords) => {
      if (typeof coords[0] === "number") {
        if (coords[0] < minLon) minLon = coords[0];
        if (coords[0] > maxLon) maxLon = coords[0];
        if (coords[1] < minLat) minLat = coords[1];
        if (coords[1] > maxLat) maxLat = coords[1];
      } else {
        for (const item of coords) visitarCoords(item);
      }
    };

    for (const feat of geojson.features) {
      visitarCoords(feat.geometry.coordinates);
    }

    const midLat = (minLat + maxLat) / 2;
    const cosLat = Math.cos((midLat * Math.PI) / 180);
    const pad = 18;
    const width = 820;
    const height = 620;
    const spanX = (maxLon - minLon) * cosLat;
    const spanY = maxLat - minLat;
    const scale = Math.min((width - 2 * pad) / spanX, (height - 2 * pad) / spanY);
    const offsetX = (width - spanX * scale) / 2;
    const offsetY = (height - spanY * scale) / 2;

    const projX = (lon) => offsetX + (lon - minLon) * cosLat * scale;
    const projY = (lat) => offsetY + (maxLat - lat) * scale;

    const anelParaPath = (anel) => {
      if (!anel.length) return "";
      let d = `M${projX(anel[0][0]).toFixed(1)},${projY(anel[0][1]).toFixed(1)}`;
      for (let i = 1; i < anel.length; i += 1) {
        d += `L${projX(anel[i][0]).toFixed(1)},${projY(anel[i][1]).toFixed(1)}`;
      }
      return d + "Z";
    };

    const geomParaPath = (geom) => {
      if (geom.type === "Polygon") {
        return geom.coordinates.map(anelParaPath).join("");
      }
      if (geom.type === "MultiPolygon") {
        return geom.coordinates
          .map((poly) => poly.map(anelParaPath).join(""))
          .join("");
      }
      return "";
    };

    const grupo = document.createElementNS(SVG_NS, "g");
    svg.appendChild(grupo);
    munPaths = new Array(dados.municipios.length);

    for (const feat of geojson.features) {
      const cod = feat.properties.id;
      const meta = munByCode.get(cod);
      if (!meta) continue;
      const path = document.createElementNS(SVG_NS, "path");
      path.setAttribute("d", geomParaPath(feat.geometry));
      path.setAttribute("class", "mun-path");
      path.dataset.munIdx = String(meta.idx);
      path.dataset.munId = cod;
      grupo.appendChild(path);
      munPaths[meta.idx] = path;
    }

    configurarInteracoesMapa(svg);
  }

  function aplicarViewBox(svg) {
    svg.setAttribute(
      "viewBox",
      `${viewBoxState.x.toFixed(1)} ${viewBoxState.y.toFixed(1)} ${viewBoxState.w.toFixed(1)} ${viewBoxState.h.toFixed(1)}`
    );
  }

  function configurarInteracoesMapa(svg) {
    let arrastando = false;
    let moveu = false;
    let inicioX = 0;
    let inicioY = 0;
    let inicioVB = { ...viewBoxState };

    const darZoom = (fator, focoX = 0.5, focoY = 0.5) => {
      const novoW = Math.max(100, Math.min(baseViewBox.w, viewBoxState.w * fator));
      const novoH = (novoW / baseViewBox.w) * baseViewBox.h;
      viewBoxState.x += (viewBoxState.w - novoW) * focoX;
      viewBoxState.y += (viewBoxState.h - novoH) * focoY;
      viewBoxState.w = novoW;
      viewBoxState.h = novoH;
      viewBoxState.x = Math.max(-40, Math.min(baseViewBox.w - novoW + 40, viewBoxState.x));
      viewBoxState.y = Math.max(-40, Math.min(baseViewBox.h - novoH + 40, viewBoxState.y));
      aplicarViewBox(svg);
    };

    document.getElementById("btn-zoom-in").addEventListener("click", () => darZoom(0.72));
    document.getElementById("btn-zoom-out").addEventListener("click", () => darZoom(1.38));
    document.getElementById("btn-zoom-reset").addEventListener("click", () => {
      viewBoxState = { ...baseViewBox };
      aplicarViewBox(svg);
    });

    svg.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      arrastando = true;
      moveu = false;
      inicioX = e.clientX;
      inicioY = e.clientY;
      inicioVB = { ...viewBoxState };
      svg.classList.add("arrastando");
    });

    window.addEventListener("pointermove", (e) => {
      if (!arrastando) return;
      const dx = e.clientX - inicioX;
      const dy = e.clientY - inicioY;
      if (Math.abs(dx) > 4 || Math.abs(dy) > 4) {
        moveu = true;
      }
      if (!moveu) return;
      const rect = svg.getBoundingClientRect();
      const escalaX = viewBoxState.w / rect.width;
      const escalaY = viewBoxState.h / rect.height;
      viewBoxState.x = inicioVB.x - dx * escalaX;
      viewBoxState.y = inicioVB.y - dy * escalaY;
      aplicarViewBox(svg);
    });

    window.addEventListener("pointerup", () => {
      arrastando = false;
      svg.classList.remove("arrastando");
    });

    svg.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        const rect = svg.getBoundingClientRect();
        const fx = (e.clientX - rect.left) / rect.width;
        const fy = (e.clientY - rect.top) / rect.height;
        darZoom(e.deltaY < 0 ? 0.82 : 1.22, fx, fy);
      },
      { passive: false }
    );

    svg.addEventListener("click", (e) => {
      if (moveu) return;
      const target = e.target.closest(".mun-path");
      if (!target) return;
      const cod = target.dataset.munId;
      const meta = munByCode.get(cod);
      if (state.excluirParciais && meta && meta.parcial === 1) return;
      state.mun = state.mun === cod ? "ALL" : cod;
      document.getElementById("filtro-municipio").value = state.mun;
      atualizarTudo();
    });
  }

  // ---------- Agregação reativa ----------
  function agregarDados() {
    const regraBit = 1 << Number(state.regra);
    const nMun = dados.municipios.length;
    const nFin = dados.finalidades.length;
    const nPor = dados.portes.length;
    const nSeg = dados.segmentos.length;

    const anoAlvoOff = state.ano === "ALL" ? -1 : Number(state.ano) - anoMin;
    const munAlvoIdx = state.mun === "ALL" ? -1 : munByCode.get(state.mun).idx;
    const finAlvo = state.fin === "ALL" ? -1 : Number(state.fin);
    const porAlvo = state.porte === "ALL" ? -1 : Number(state.porte);
    const segAlvo = state.seg === "ALL" ? -1 : Number(state.seg);
    const semFiltroDimensao = finAlvo === -1 && porAlvo === -1 && segAlvo === -1;

    const munTot = new Array(nMun).fill(0);
    const munExp = new Array(nMun).fill(0);
    const munElegivel = new Array(nMun).fill(true);

    for (let m = 0; m < nMun; m += 1) {
      const info = dados.municipios[m];
      if (state.excluirParciais && info[3] === 1) munElegivel[m] = false;
      if (state.uf !== "ALL" && info[2] !== state.uf) munElegivel[m] = false;
      if (munAlvoIdx !== -1 && m !== munAlvoIdx) munElegivel[m] = false;
    }

    const porAno = Array.from({ length: totalAnos }, (_, off) => ({
      ano: anoMin + off,
      tot: 0,
      exp: 0,
      contratos: 0,
    }));
    const porFin = Array.from({ length: nFin }, (_, idx) => ({
      idx,
      rotulo: dados.finalidades[idx],
      cod: "",
      tot: 0,
      exp: 0,
      contratos: 0,
    }));
    const porPor = Array.from({ length: nPor }, (_, idx) => ({
      idx,
      cod: dados.portes[idx][0],
      rotulo: dados.portes[idx][1],
      tot: 0,
      exp: 0,
      contratos: 0,
    }));
    const porSeg = Array.from({ length: nSeg }, (_, idx) => ({
      idx,
      cod: "",
      rotulo: formatarSegmentoIF(dados.segmentos[idx]),
      tot: 0,
      exp: 0,
      contratos: 0,
    }));

    let totalCent = 0;
    let expCent = 0;
    let contratosRecorte = 0;

    if (semFiltroDimensao) {
      for (let m = 0; m < nMun; m += 1) {
        if (!munElegivel[m]) continue;
        for (let a = 0; a < totalAnos; a += 1) {
          const cel = munAnoGrade[m * totalAnos + a];
          if (!cel || cel.valorCent === 0) continue;
          const exposto = (cel.bitmask & regraBit) !== 0;
          porAno[a].tot += cel.valorCent;
          if (exposto) porAno[a].exp += cel.valorCent;
          porAno[a].contratos += cel.contratos;

          if (anoAlvoOff === -1 || a === anoAlvoOff) {
            totalCent += cel.valorCent;
            munTot[m] += cel.valorCent;
            if (exposto) {
              expCent += cel.valorCent;
              munExp[m] += cel.valorCent;
            }
            contratosRecorte += cel.contratos;
          }
        }
      }
    }

    for (const r of dados.recortes) {
      const [m, a, f, p, s, , contratos, valCent] = r;
      if (!munElegivel[m]) continue;

      const cel = munAnoGrade[m * totalAnos + a];
      const exposto = cel ? (cel.bitmask & regraBit) !== 0 : false;
      const matchAno = anoAlvoOff === -1 || a === anoAlvoOff;
      const matchFin = finAlvo === -1 || f === finAlvo;
      const matchPor = porAlvo === -1 || p === porAlvo;
      const matchSeg = segAlvo === -1 || s === segAlvo;

      if (!semFiltroDimensao && matchFin && matchPor && matchSeg) {
        porAno[a].tot += valCent;
        if (exposto) porAno[a].exp += valCent;
        porAno[a].contratos += contratos;
      }

      if (matchAno && matchPor && matchSeg) {
        porFin[f].tot += valCent;
        if (exposto) porFin[f].exp += valCent;
        porFin[f].contratos += contratos;
      }
      if (matchAno && matchFin && matchSeg) {
        porPor[p].tot += valCent;
        if (exposto) porPor[p].exp += valCent;
        porPor[p].contratos += contratos;
      }
      if (matchAno && matchFin && matchPor) {
        porSeg[s].tot += valCent;
        if (exposto) porSeg[s].exp += valCent;
        porSeg[s].contratos += contratos;
      }

      if (!semFiltroDimensao && matchAno && matchFin && matchPor && matchSeg) {
        totalCent += valCent;
        munTot[m] += valCent;
        if (exposto) {
          expCent += valCent;
          munExp[m] += valCent;
        }
        contratosRecorte += contratos;
      }
    }

    return {
      totalCent,
      expCent,
      contratosRecorte,
      munTot,
      munExp,
      munElegivel,
      porAno,
      porFin,
      porPor,
      porSeg,
    };
  }

  // ---------- Renderização de componentes ----------
  function atualizarResumoRecorte() {
    const partes = [state.ano === "ALL" ? `${anoMin}–${anoMax}` : `Ano ${state.ano}`];
    partes.push(state.uf === "ALL" ? "9 UFs" : state.uf);
    if (state.mun !== "ALL") {
      const m = munByCode.get(state.mun);
      partes.push(m ? m.nome : state.mun);
    } else {
      partes.push(state.excluirParciais ? "751 mun. (100% na Amazônia Legal)" : "772 mun.");
    }
    if (state.fin !== "ALL") partes.push(dados.finalidades[Number(state.fin)]);
    if (state.porte !== "ALL") partes.push(dados.portes[Number(state.porte)][1]);
    if (state.seg !== "ALL") partes.push(formatarSegmentoIF(dados.segmentos[Number(state.seg)]));

    const texto = partes.join(" • ");
    document.getElementById("resumo-recorte").textContent = texto;
    document.getElementById("resumo-recorte-mobile").textContent = texto;
  }

  function atualizarKPIs(agg) {
    const regraInfo = REGRAS_DIDATICAS[Number(state.regra)] || REGRAS_DIDATICAS[0];
    const periodoTxt = state.ano === "ALL" ? `${anoMin}–${anoMax}` : `Ano ${state.ano}`;

    // Card 1: Crédito localizado
    const kpiTot = document.getElementById("kpi-valor-total");
    kpiTot.textContent = formatarCompactoBRL(agg.totalCent);
    kpiTot.title = `Valor exato: ${fmtBRL.format(agg.totalCent / 100)}`;
    document.getElementById("kpi-valor-total-detalhe").textContent = `${periodoTxt} • R$ nominais`;

    // Card 2: Crédito em municípios expostos (% em destaque + valor e regra)
    document.getElementById("kpi-pct-exposto").textContent = fmtPct(agg.expCent, agg.totalCent);
    const kpiExpDet = document.getElementById("kpi-valor-exposto-detalhe");
    kpiExpDet.textContent = `${formatarCompactoBRL(agg.expCent)} • ${regraInfo.curto}`;
    kpiExpDet.title = `Valor exato em municípios expostos: ${fmtBRL.format(agg.expCent / 100)}`;

    // Card 3: Contratos no recorte
    let munsComCredito = 0;
    let munsExpostos = 0;
    for (let m = 0; m < dados.municipios.length; m += 1) {
      if (agg.munTot[m] > 0) munsComCredito += 1;
      if (agg.munExp[m] > 0) munsExpostos += 1;
    }

    const kpiCont = document.getElementById("kpi-contratos");
    kpiCont.textContent = formatarCompactoContratos(agg.contratosRecorte);
    kpiCont.title = `Soma no recorte: ${fmtInt.format(agg.contratosRecorte)} contratos (não aditivo entre grupos/anos)`;
    document.getElementById("kpi-contratos-detalhe").textContent =
      `${munsExpostos} de ${munsComCredito} mun. com crédito exposto`;

    // Card 4: Sem município no Sicor (9 UFs)
    const kpiSem = document.getElementById("kpi-sem-municipio");
    const kpiSemDet = document.getElementById("kpi-sem-municipio-detalhe");
    if (state.ano === "ALL") {
      let univ = 0;
      let semComp = 0;
      for (const info of Object.values(dados.cobertura_9_ufs)) {
        univ += info.valor_universo_centavos;
        semComp += info.valor_sem_complemento_centavos;
      }
      kpiSem.textContent = fmtPct(semComp, univ);
      kpiSemDet.textContent = "Crédito fora do complemento público";
      kpiSemDet.title =
        `Acumulado 2013–2023 nas 9 UFs: subiu de 37,68% (2013) para 68,46% (2023).`;
    } else {
      const cob = dados.cobertura_9_ufs[state.ano];
      kpiSem.textContent = cob
        ? `${cob.pct_sem_complemento.toFixed(2).replace(".", ",")}%`
        : "—";
      kpiSemDet.textContent = "Crédito fora do complemento público";
      kpiSemDet.title = cob
        ? `${formatarCompactoBRL(cob.valor_sem_complemento_centavos)} de ${formatarCompactoBRL(cob.valor_universo_centavos)} sem município em ${state.ano}`
        : "Sem dado de cobertura";
    }
  }

  function atualizarMapa(agg) {
    const expValoresPositivos = agg.munExp.filter((v) => v > 0).sort((a, b) => a - b);
    const quantil = (p) => {
      if (!expValoresPositivos.length) return 0;
      return expValoresPositivos[
        Math.min(expValoresPositivos.length - 1, Math.floor(p * expValoresPositivos.length))
      ];
    };
    const q25 = quantil(0.25);
    const q50 = quantil(0.5);
    const q75 = quantil(0.75);

    const corExposto = (val) => {
      if (val >= q75) return "#8c2d19";
      if (val >= q50) return "#c8553d";
      if (val >= q25) return "#e07a5f";
      return "#f4b982";
    };

    const legendaFaixas = document.getElementById("legenda-faixas-expostos");
    if (!expValoresPositivos.length) {
      legendaFaixas.innerHTML = `<span class="legenda-item">Nenhum município exposto neste recorte.</span>`;
    } else if (expValoresPositivos[0] === expValoresPositivos[expValoresPositivos.length - 1]) {
      legendaFaixas.innerHTML = `<span class="legenda-item"><i class="swatch swatch-q4"></i> ${formatarCompactoBRL(q75)}</span>`;
    } else {
      legendaFaixas.innerHTML = `
        <span class="legenda-item"><i class="swatch swatch-q1"></i> Até ${formatarCompactoBRL(q25)}</span>
        <span class="legenda-item"><i class="swatch swatch-q2"></i> ${formatarCompactoBRL(q25)} – ${formatarCompactoBRL(q50)}</span>
        <span class="legenda-item"><i class="swatch swatch-q3"></i> ${formatarCompactoBRL(q50)} – ${formatarCompactoBRL(q75)}</span>
        <span class="legenda-item"><i class="swatch swatch-q4"></i> Acima de ${formatarCompactoBRL(q75)}</span>
      `;
    }

    for (let m = 0; m < dados.municipios.length; m += 1) {
      const path = munPaths[m];
      if (!path) continue;
      const info = dados.municipios[m];
      const ehParcialExcluido = state.excluirParciais && info[3] === 1;

      path.classList.toggle("selecionado", state.mun === info[0]);
      path.classList.toggle("excluido", ehParcialExcluido);

      if (ehParcialExcluido) {
        path.style.fill = "#cbd5e1";
        path.style.opacity = "0.45";
        continue;
      }

      if (!agg.munElegivel[m]) {
        path.style.fill = "#eceee9";
        path.style.opacity = "0.42";
        continue;
      }

      path.style.opacity = "1";
      const tot = agg.munTot[m];
      const exp = agg.munExp[m];
      if (exp > 0) {
        path.style.fill = corExposto(exp);
      } else if (tot > 0) {
        path.style.fill = "#3b82a6";
      } else {
        path.style.fill = "#e5e7eb";
      }
    }
  }

  function atualizarEvolucaoAnual(agg) {
    const svg = document.getElementById("grafico-evolucao");
    svg.innerHTML = "";
    const W = 560;
    const H = 250;
    const padL = 44;
    const padR = 42;
    const padT = 22;
    const padB = 40;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const maxReaisBi = Math.max(
      0.1,
      ...agg.porAno.map((d) => d.tot / 1e11)
    );
    const topoBi = maxReaisBi >= 4
      ? Math.ceil((maxReaisBi * 1.1) / 4) * 4
      : Number((maxReaisBi * 1.15).toPrecision(2));

    const criar = (tag, attrs) => {
      const el = document.createElementNS(SVG_NS, tag);
      for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
      return el;
    };

    for (let i = 0; i <= 4; i += 1) {
      const frac = i / 4;
      const y = padT + plotH * (1 - frac);
      svg.appendChild(
        criar("line", {
          x1: padL,
          y1: y,
          x2: W - padR,
          y2: y,
          stroke: i === 0 ? "#9ca3af" : "#e5e7eb",
          "stroke-width": 1,
        })
      );
      const valBi = topoBi * frac;
      const label = valBi >= 10 ? valBi.toFixed(0) : valBi.toFixed(1).replace(".", ",");
      const txtL = criar("text", {
        x: padL - 6,
        y: y + 3.5,
        "text-anchor": "end",
        "font-size": 10,
        fill: "#526056",
      });
      txtL.textContent = label;
      svg.appendChild(txtL);
    }

    for (const pct of [0, 50, 100]) {
      const y = padT + plotH * (1 - pct / 100);
      const txtR = criar("text", {
        x: W - padR + 6,
        y: y + 3.5,
        "text-anchor": "start",
        "font-size": 10,
        fill: "#1b4332",
      });
      txtR.textContent = `${pct}%`;
      svg.appendChild(txtR);
    }

    const titL = criar("text", {
      x: padL,
      y: 12,
      "font-size": 10,
      "font-weight": 700,
      fill: "#526056",
    });
    titL.textContent = "R$ bilhões (nominais)";
    svg.appendChild(titL);

    const titR = criar("text", {
      x: W - padR,
      y: 12,
      "text-anchor": "end",
      "font-size": 10,
      "font-weight": 700,
      fill: "#1b4332",
    });
    titR.textContent = "% exposto";
    svg.appendChild(titR);

    const step = plotW / agg.porAno.length;
    const barW = Math.min(26, step * 0.62);
    const pontosLinha = [];

    agg.porAno.forEach((d, idx) => {
      const cx = padL + step * (idx + 0.5);
      const bx = cx - barW / 2;
      const hTot = ((d.tot / 1e11) / topoBi) * plotH;
      const hExp = ((d.exp / 1e11) / topoBi) * plotH;
      const hAbaixo = Math.max(0, hTot - hExp);
      const ativo = state.ano === String(d.ano);
      const apagado = state.ano !== "ALL" && !ativo;

      const g = criar("g", {
        style: "cursor:pointer",
        opacity: apagado ? "0.38" : "1",
      });

      g.appendChild(
        criar("rect", {
          x: bx,
          y: padT + plotH - hExp,
          width: barW,
          height: hExp,
          rx: 2,
          fill: "#c8553d",
        })
      );
      g.appendChild(
        criar("rect", {
          x: bx,
          y: padT + plotH - hTot,
          width: barW,
          height: hAbaixo,
          rx: 2,
          fill: "#3b82a6",
        })
      );

      if (ativo) {
        g.appendChild(
          criar("rect", {
            x: bx - 2,
            y: padT + plotH - hTot - 2,
            width: barW + 4,
            height: hTot + 4,
            fill: "none",
            stroke: "#111827",
            "stroke-width": 1.6,
            rx: 3,
          })
        );
      }

      const txtAno = criar("text", {
        x: cx,
        y: padT + plotH + 15,
        "text-anchor": "middle",
        "font-size": 10,
        "font-weight": ativo ? 700 : 500,
        fill: ativo ? "#111827" : "#526056",
      });
      txtAno.textContent = String(d.ano);
      g.appendChild(txtAno);

      g.addEventListener("mouseenter", (ev) => {
        mostrarTooltip(
          ev,
          `<strong>Ano ${d.ano}</strong>
           <div class="tt-linha"><span>Crédito localizado:</span><span>${formatarCompactoBRL(d.tot)}</span></div>
           <div class="tt-linha"><span>Em mun. expostos:</span><span>${formatarCompactoBRL(d.exp)}</span></div>
           <div class="tt-linha"><span>% exposto:</span><span>${fmtPct(d.exp, d.tot)}</span></div>`
        );
      });
      g.addEventListener("mousemove", moverTooltip);
      g.addEventListener("mouseleave", esconderTooltip);
      g.addEventListener("click", () => {
        state.ano = state.ano === String(d.ano) ? "ALL" : String(d.ano);
        document.getElementById("filtro-ano").value = state.ano;
        atualizarTudo();
      });

      svg.appendChild(g);

      if (d.tot > 0) {
        const pct = (d.exp / d.tot) * 100;
        const py = padT + plotH * (1 - pct / 100);
        pontosLinha.push({ cx, py, pct, ano: d.ano });
      }
    });

    if (pontosLinha.length > 1) {
      svg.appendChild(
        criar("polyline", {
          points: pontosLinha.map((p) => `${p.cx.toFixed(1)},${p.py.toFixed(1)}`).join(" "),
          fill: "none",
          stroke: "#1b4332",
          "stroke-width": 2,
          "pointer-events": "none",
        })
      );
    }
    for (const p of pontosLinha) {
      svg.appendChild(
        criar("circle", {
          cx: p.cx,
          cy: p.py,
          r: 3.3,
          fill: "#1b4332",
          stroke: "#ffffff",
          "stroke-width": 1.2,
          "pointer-events": "none",
        })
      );
    }

    const leg = criar("text", {
      x: padL,
      y: H - 6,
      "font-size": 10,
      fill: "#526056",
    });
    leg.textContent = "Laranja: exposto • Azul: abaixo do limiar • Linha verde: % exposto";
    svg.appendChild(leg);
  }

  function renderizarBarrasDimensao(containerId, avisoId, itens, campoFiltro) {
    const container = document.getElementById(containerId);
    const avisoEl = document.getElementById(avisoId);
    const ativoAtual = state[campoFiltro];

    const visiveis = [];
    let ocultosZerados = 0;
    for (const item of itens) {
      if (item.tot > 0 || ativoAtual === String(item.idx)) {
        visiveis.push(item);
      } else {
        ocultosZerados += 1;
      }
    }

    const ordenados = visiveis.sort((a, b) => b.tot - a.tot);
    const maxTot = Math.max(1, ...ordenados.map((i) => i.tot));

    if (!ordenados.length) {
      container.innerHTML = `<p class="aviso-ocultos">Sem registros neste recorte.</p>`;
    } else {
      container.innerHTML = ordenados
        .map((item) => {
          const largTot = (item.tot / maxTot) * 100;
          const fracExp = item.tot > 0 ? (item.exp / item.tot) * largTot : 0;
          const fracAbaixo = Math.max(0, largTot - fracExp);
          const ehAtivo = ativoAtual === String(item.idx);
          const badgeCod = item.cod
            ? `<span class="cod-discreto">${escaparHtml(item.cod)}</span>`
            : "";
          return `
            <div class="barra-item ${ehAtivo ? "ativo" : ""}" data-idx="${item.idx}">
              <div class="barra-linha-texto">
                <span class="barra-rotulo">${escaparHtml(item.rotulo)}${badgeCod}</span>
                <span class="barra-numeros">${formatarCompactoBRL(item.tot)} (${fmtPct(item.exp, item.tot)})</span>
              </div>
              <div class="barra-trilho">
                <div class="barra-preench-exp" style="width:${fracExp.toFixed(2)}%"></div>
                <div class="barra-preench-abaixo" style="width:${fracAbaixo.toFixed(2)}%"></div>
              </div>
            </div>
          `;
        })
        .join("");
    }

    if (ocultosZerados > 0) {
      avisoEl.hidden = false;
      avisoEl.textContent =
        ocultosZerados === 1
          ? "1 categoria sem operações neste recorte (R$ 0,00) foi ocultada."
          : `${ocultosZerados} categorias sem operações neste recorte (R$ 0,00) foram ocultadas.`;
    } else {
      avisoEl.hidden = true;
      avisoEl.textContent = "";
    }

    const porIdx = new Map(ordenados.map((item) => [String(item.idx), item]));
    container.querySelectorAll(".barra-item").forEach((el) => {
      const item = porIdx.get(el.dataset.idx);
      el.addEventListener("mouseenter", (ev) => {
        if (!item) return;
        mostrarTooltip(
          ev,
          `<strong>${escaparHtml(item.rotulo)}${item.cod ? ` (${escaparHtml(item.cod)})` : ""}</strong>
           <div class="tt-linha"><span>Crédito localizado:</span><span>${fmtBRL.format(item.tot / 100)}</span></div>
           <div class="tt-linha"><span>Em mun. expostos:</span><span>${fmtBRL.format(item.exp / 100)} (${fmtPct(item.exp, item.tot)})</span></div>
           <div class="tt-linha"><span>Contratos no recorte:</span><span>${fmtInt.format(item.contratos)}</span></div>`
        );
      });
      el.addEventListener("mousemove", moverTooltip);
      el.addEventListener("mouseleave", esconderTooltip);
      el.addEventListener("click", () => {
        const idx = el.dataset.idx;
        state[campoFiltro] = state[campoFiltro] === idx ? "ALL" : idx;
        const selectId =
          campoFiltro === "fin"
            ? "filtro-finalidade"
            : campoFiltro === "porte"
            ? "filtro-porte"
            : "filtro-segmento";
        document.getElementById(selectId).value = state[campoFiltro];
        atualizarTudo();
      });
    });
  }

  function atualizarTop10(agg) {
    const lista = [];
    for (let m = 0; m < dados.municipios.length; m += 1) {
      if (agg.munTot[m] <= 0) continue;
      const info = dados.municipios[m];
      lista.push({
        id: info[0],
        nome: info[1],
        uf: info[2],
        parcial: info[3],
        tot: agg.munTot[m],
        exp: agg.munExp[m],
      });
    }
    lista.sort((a, b) => b.tot - a.tot);
    const top10 = lista.slice(0, 10);
    const tbody = document.getElementById("tbody-top10");

    if (!top10.length) {
      tbody.innerHTML = `<tr><td colspan="4">Nenhum município com crédito localizado neste recorte.</td></tr>`;
      return;
    }

    tbody.innerHTML = top10
      .map(
        (m, idx) => `
          <tr data-mun-id="${m.id}">
            <td>${idx + 1}</td>
            <td>${escaparHtml(m.nome)} (${m.uf})${m.parcial ? '<span class="badge-parcial">Parcial</span>' : ""}</td>
            <td class="num">${formatarCompactoBRL(m.tot)}</td>
            <td class="num">${fmtPct(m.exp, m.tot)}</td>
          </tr>
        `
      )
      .join("");

    tbody.querySelectorAll("tr[data-mun-id]").forEach((tr) => {
      tr.addEventListener("click", () => {
        const cod = tr.dataset.munId;
        state.mun = state.mun === cod ? "ALL" : cod;
        document.getElementById("filtro-municipio").value = state.mun;
        atualizarTudo();
      });
    });
  }

  // ---------- Tooltip ----------
  const tooltipEl = document.getElementById("tooltip");

  function mostrarTooltip(ev, html) {
    tooltipEl.innerHTML = html;
    tooltipEl.hidden = false;
    moverTooltip(ev);
  }

  function moverTooltip(ev) {
    if (tooltipEl.hidden) return;
    const margem = 14;
    const rect = tooltipEl.getBoundingClientRect();
    let x = ev.clientX + margem;
    let y = ev.clientY + margem;
    if (ev.type === "focus") {
      const box = ev.target.getBoundingClientRect();
      x = box.left;
      y = box.bottom + 8;
    }
    if (x + rect.width > window.innerWidth - 8) {
      x = Math.max(8, window.innerWidth - rect.width - 8);
    }
    if (y + rect.height > window.innerHeight - 8) {
      y = Math.max(8, (ev.clientY || y) - rect.height - margem);
    }
    tooltipEl.style.left = `${x}px`;
    tooltipEl.style.top = `${y}px`;
  }

  function esconderTooltip() {
    tooltipEl.hidden = true;
  }

  function anexarTooltipsMapa(agg) {
    const svg = document.getElementById("mapa-svg");
    const regraIdx = Number(state.regra);
    const regraBit = 1 << regraIdx;
    const usaJanela3a = regraIdx < 2;

    svg.onmousemove = (ev) => {
      const target = ev.target.closest(".mun-path");
      if (!target) {
        esconderTooltip();
        return;
      }
      const m = Number(target.dataset.munIdx);
      const info = dados.municipios[m];
      const ehParcial = info[3] === 1;
      const excluido = state.excluirParciais && ehParcial;

      const tot = agg.munTot[m];
      const exp = agg.munExp[m];

      let desmLabel = "";
      let desmValor = "";
      let anosAcima = 0;

      if (state.ano !== "ALL") {
        const aOff = Number(state.ano) - anoMin;
        const cel = munAnoGrade[m * totalAnos + aOff];
        desmLabel = usaJanela3a
          ? `Perda nos 3 anos anteriores (${state.ano}):`
          : `Perda registrada em ${state.ano}:`;
        desmValor = cel ? formatarKm2(usaJanela3a ? cel.desm3a : cel.desmAno) : "0,00 km²";
      } else {
        let acum = 0;
        for (let a = 0; a < totalAnos; a += 1) {
          const cel = munAnoGrade[m * totalAnos + a];
          if (!cel) continue;
          acum += cel.desmAno;
          if ((cel.bitmask & regraBit) !== 0) anosAcima += 1;
        }
        desmLabel = "Perda acumulada (2013–2023):";
        desmValor = `${formatarKm2(acum)} (${anosAcima}/${totalAnos} anos acima do limiar)`;
      }

      let status = "Sem crédito no recorte";
      if (excluido) {
        status = "Excluído (apenas 751 mun. 100% dentro)";
      } else if (tot > 0) {
        if (exp === tot) status = "Exposto (100% do crédito)";
        else if (exp === 0) status = "Abaixo do limiar (0% exposto)";
        else status = `Misto entre anos (${fmtPct(exp, tot)} exposto)`;
      }

      mostrarTooltip(
        ev,
        `<strong>${escaparHtml(info[1])} (${info[2]})</strong>
         ${ehParcial ? '<div><span class="tt-badge">Cruza a fronteira da Amazônia Legal (MA)</span></div>' : ""}
         <div class="tt-linha"><span>Crédito localizado:</span><span>${fmtBRL.format(tot / 100)}</span></div>
         <div class="tt-linha"><span>${desmLabel}</span><span>${desmValor}</span></div>
         <div class="tt-linha"><span>Situação:</span><span>${status}</span></div>`
      );
    };

    svg.onmouseleave = esconderTooltip;
  }

  function atualizarTudo() {
    if (!dados || !geojson) return;
    atualizarExplicacaoRegra();
    atualizarResumoRecorte();
    const agg = agregarDados();
    atualizarKPIs(agg);
    atualizarMapa(agg);
    anexarTooltipsMapa(agg);
    atualizarEvolucaoAnual(agg);
    renderizarBarrasDimensao("barras-finalidade", "aviso-ocultos-finalidade", agg.porFin, "fin");
    renderizarBarrasDimensao("barras-porte", "aviso-ocultos-porte", agg.porPor, "porte");
    renderizarBarrasDimensao("barras-segmento", "aviso-ocultos-segmento", agg.porSeg, "seg");
    atualizarTop10(agg);
  }

  // ---------- Eventos ----------
  function configurarEventos() {
    document.querySelectorAll(".aba-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const alvo = btn.dataset.tab;
        document.querySelectorAll(".aba-btn").forEach((b) => {
          const ativa = b.dataset.tab === alvo;
          b.classList.toggle("ativa", ativa);
          b.setAttribute("aria-selected", String(ativa));
        });
        document.getElementById("painel-explorar").hidden = alvo !== "explorar";
        document.getElementById("painel-nota").hidden = alvo !== "nota";
      });
    });

    const btnToggleFiltros = document.getElementById("btn-toggle-filtros");
    const sidebar = document.getElementById("sidebar-filtros");
    btnToggleFiltros.addEventListener("click", () => {
      const recolhida = sidebar.classList.toggle("recolhida");
      btnToggleFiltros.setAttribute("aria-expanded", String(!recolhida));
      btnToggleFiltros.textContent = recolhida ? "Mostrar filtros" : "Ocultar filtros";
    });

    const btnComoLer = document.getElementById("btn-como-ler");
    const popComoLer = document.getElementById("popover-como-ler");
    btnComoLer.addEventListener("click", (e) => {
      e.stopPropagation();
      const abrir = popComoLer.hidden;
      popComoLer.hidden = !abrir;
      btnComoLer.setAttribute("aria-expanded", String(abrir));
    });

    const btnEntenderRegra = document.getElementById("btn-entender-regra");
    const boxExplicacaoRegra = document.getElementById("explicacao-regra");
    btnEntenderRegra.addEventListener("click", () => {
      const abrir = boxExplicacaoRegra.hidden;
      boxExplicacaoRegra.hidden = !abrir;
      btnEntenderRegra.setAttribute("aria-expanded", String(abrir));
    });
    document.addEventListener("click", (e) => {
      if (!popComoLer.hidden && !popComoLer.contains(e.target) && e.target !== btnComoLer) {
        popComoLer.hidden = true;
        btnComoLer.setAttribute("aria-expanded", "false");
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        popComoLer.hidden = true;
        btnComoLer.setAttribute("aria-expanded", "false");
        esconderTooltip();
      }
    });

    document.querySelectorAll(".dica-icone[data-dica]").forEach((btn) => {
      const exibirDica = (ev) => {
        mostrarTooltip(ev, `<span>${escaparHtml(btn.dataset.dica)}</span>`);
      };
      btn.addEventListener("mouseenter", exibirDica);
      btn.addEventListener("focus", exibirDica);
      btn.addEventListener("mousemove", moverTooltip);
      btn.addEventListener("mouseleave", esconderTooltip);
      btn.addEventListener("blur", esconderTooltip);
      btn.addEventListener("click", (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        if (tooltipEl.hidden) exibirDica(ev);
        else esconderTooltip();
      });
    });

    const ligarSelect = (id, campo, aoMudar) => {
      document.getElementById(id).addEventListener("change", (e) => {
        state[campo] = e.target.value;
        if (aoMudar) aoMudar();
        atualizarTudo();
      });
    };

    ligarSelect("filtro-ano", "ano");
    ligarSelect("filtro-uf", "uf", atualizarListaMunicipios);
    ligarSelect("filtro-municipio", "mun");
    ligarSelect("filtro-finalidade", "fin");
    ligarSelect("filtro-porte", "porte");
    ligarSelect("filtro-segmento", "seg");
    ligarSelect("filtro-regra", "regra");

    document.getElementById("filtro-excluir-parciais").addEventListener("change", (e) => {
      state.excluirParciais = e.target.checked;
      atualizarListaMunicipios();
      atualizarTudo();
    });

    document.getElementById("btn-limpar").addEventListener("click", () => {
      state = { ...ESTADO_INICIAL };
      document.getElementById("filtro-ano").value = "ALL";
      document.getElementById("filtro-uf").value = "ALL";
      document.getElementById("filtro-finalidade").value = "ALL";
      document.getElementById("filtro-porte").value = "ALL";
      document.getElementById("filtro-segmento").value = "ALL";
      document.getElementById("filtro-regra").value = "0";
      document.getElementById("filtro-excluir-parciais").checked = false;
      atualizarListaMunicipios();
      viewBoxState = { ...baseViewBox };
      aplicarViewBox(document.getElementById("mapa-svg"));
      atualizarTudo();
    });
  }

  // ---------- Bootstrap ----------
  async function iniciar() {
    const banner = document.getElementById("banner-status");
    try {
      configurarEventos();
      const [respGeo, respDados, respNota] = await Promise.all([
        fetch("./data/municipios_amazonia_legal.geojson"),
        fetch("./data/painel_dados.json"),
        fetch("./data/nota_analitica.md"),
      ]);

      if (!respGeo.ok || !respDados.ok || !respNota.ok) {
        throw new Error(
          `Falha ao carregar arquivos locais (${respGeo.status}/${respDados.status}/${respNota.status}).`
        );
      }

      const [geoJsonData, painelData, notaTexto] = await Promise.all([
        respGeo.json(),
        respDados.json(),
        respNota.text(),
      ]);

      geojson = geoJsonData;
      dados = painelData;

      construirIndices();
      preencherFiltros();
      construirMapa();
      atualizarTudo();

      document.getElementById("nota-conteudo").innerHTML = renderizarMarkdown(notaTexto);
      banner.classList.add("oculto");
    } catch (erro) {
      banner.classList.add("erro");
      banner.textContent =
        `Não foi possível carregar os dados do painel (${erro.message}). ` +
        `Execute via servidor HTTP local (ex.: python3 -m http.server --directory app) ou no GitHub Pages.`;
      console.error(erro);
    }
  }

  document.addEventListener("DOMContentLoaded", iniciar);
})();
