/* Grovan · Programa de Parceiros: cadastro pelo site (código na hora) e entrada no painel.
   Usado em /parceiros/ e /contadores/. Fala com o Supabase só pelas funções públicas
   parceiro_cadastrar (cria o parceiro) — nada de chave secreta aqui. */
window.GrovanParceiro = (function () {
  const URL_SB = "https://gemsxocgwkpkgapgflkt.supabase.co";
  const KEY = "sb_publishable_CIgMVDHTDKmTEfzttKyCqA_WktHZV13";
  const $ = (raiz, id) => raiz.querySelector("#" + id);
  async function rpc(nome, corpo) {
    const r = await fetch(URL_SB + "/rest/v1/rpc/" + nome, { method: "POST", headers: { "content-type": "application/json", apikey: KEY, authorization: "Bearer " + KEY }, body: JSON.stringify(corpo) });
    if (!r.ok) throw new Error("Não foi possível concluir agora. Tente de novo em instantes.");
    return r.json();
  }
  async function copiar(t) { try { await navigator.clipboard.writeText(t); } catch (e) { const a = document.createElement("textarea"); a.value = t; document.body.appendChild(a); a.select(); document.execCommand("copy"); a.remove(); } }
  function esc(t) { return String(t ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

  /* Liga o formulário. opcoes: { raiz, tipo: "afiliado"|"contabilidade", painel: "painel/" } */
  function montar(opcoes) {
    const raiz = opcoes.raiz, f = $(raiz, "cad-form"), erro = $(raiz, "cad-erro"), bt = $(raiz, "cad-enviar");
    const v = id => { const e = $(raiz, id); return e ? (e.type === "checkbox" ? e.checked : e.value.trim()) : ""; };
    f.addEventListener("submit", async ev => {
      ev.preventDefault(); erro.hidden = true;
      const falha = m => { erro.textContent = m; erro.hidden = false; };
      const nome = v("cad-nome"), wa = v("cad-whats").replace(/\D/g, ""), pin = v("cad-pin"), pin2 = v("cad-pin2");
      if (opcoes.tipo === "contabilidade" && v("cad-escritorio").length < 2) return falha("Digite o nome do escritório.");
      if (nome.length < 2) return falha("Digite o seu nome.");
      if (wa.length < 10 || wa.length > 13) return falha("Digite o WhatsApp com DDD, só números. Exemplo: 11 91234-5678.");
      if (!/^\d{6}$/.test(pin)) return falha("Crie um PIN com 6 números. É com ele que você entra no painel.");
      if (pin !== pin2) return falha("Os dois PINs estão diferentes. Digite de novo.");
      if (!v("cad-aceite")) return falha("Marque que leu e aceita as regras do programa.");
      bt.disabled = true; bt.textContent = "Criando o seu código...";
      try {
        const d = await rpc("parceiro_cadastrar", { p: {
          tipo: opcoes.tipo, categoria: v("cad-perfil") || (opcoes.tipo === "contabilidade" ? "contador" : "outro"),
          nome, escritorio: v("cad-escritorio") || null, whatsapp: wa, email: v("cad-email") || null,
          cidade: v("cad-cidade") || null, uf: v("cad-uf") || null, pix: v("cad-pix") || null, pin, aceite: true } });
        if (!d || d.erro) throw new Error((d && d.erro) || "Não foi possível concluir o cadastro.");
        try { localStorage.setItem("grovan-parceiro-codigo", d.codigo); sessionStorage.setItem("grovan-parceiro-entrar", JSON.stringify({ c: d.codigo, p: pin })); } catch (e) {}
        try { (window.dataLayer = window.dataLayer || []).push({ event: "grovan_parceiro_cadastro", tipo: opcoes.tipo }); if (typeof window.gtag === "function") window.gtag("event", "conversion", { send_to: "AW-18571419958/SXeTCPrlzscdELbCxZdF" }); } catch (e) {}
        f.hidden = true;
        const ok = $(raiz, "cad-ok");
        ok.innerHTML = '<h2 style="margin:0">Pronto! Você já é parceiro 🎉</h2>' +
          '<p style="margin:0;line-height:1.6">Este é o seu código de indicação. Ele também fica no seu painel.</p>' +
          '<p style="margin:0;font-family:var(--fonte-titulo);font-size:30px;font-weight:800;letter-spacing:.04em;color:var(--verde-texto)">' + esc(d.codigo) + '</p>' +
          '<p class="calc-fonte" style="margin:0;overflow-wrap:anywhere">Seu link: <b>' + esc(d.link) + '</b></p>' +
          (d.status === "pendente" ? '<p class="calc-fonte" style="margin:0">Seu cadastro está em análise. Você já pode entrar no painel; o link passa a funcionar assim que for aprovado.</p>' : '') +
          '<a class="calc-botao" style="text-align:center;text-decoration:none" href="' + opcoes.painel + '">Entrar no meu painel</a>' +
          '<button class="calc-botao" type="button" id="cad-copiar" style="background:var(--broto);color:#1F3A0E">Copiar meu link</button>' +
          '<p class="calc-fonte" style="margin:0">Guarde o código e o PIN que você criou. No painel estão as mensagens prontas e as imagens para divulgar.</p>';
        ok.hidden = false;
        $(raiz, "cad-copiar").addEventListener("click", async e => { await copiar(d.link); e.target.textContent = "Link copiado!"; });
        ok.scrollIntoView({ behavior: "smooth", block: "center" });
      } catch (e) { falha(e.message); }
      finally { bt.disabled = false; bt.textContent = opcoes.botao || "Quero meu código"; }
    });
  }
  return { montar, rpc };
})();
