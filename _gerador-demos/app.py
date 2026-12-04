"""Gerador de Demos da Grovan - janela do programa."""
import json
import os
import subprocess
import sys
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import motor

CONFIG = Path(os.environ.get("APPDATA", Path.home())) / "GeradorDemosGrovan" / "config.json"
VERDE, BROTO, FUNDO = "#0F3D2E", "#B8E35A", "#F6F5F0"

CAMPOS = [
    ("kit", "Kit"), ("nome", "Nome completo"), ("nome_curto", "Nome curto (logo)"),
    ("subtitulo", "Subtítulo"), ("cidade", "Cidade - UF"), ("endereco", "Endereço"),
    ("bairro", "Bairro"), ("instagram", "Instagram"), ("telefone", "Telefone"),
    ("cor", "Cor principal (#RRGGBB)"), ("chamada", "Frase pequena do topo"),
    ("titulo", "Título grande"), ("texto", "Texto do topo"), ("aviso", "Faixa de aviso (loja)"),
    ("nota_google", "Nota no Google (oficina)"), ("contato", "Nome de quem atende"),
]
AJUDA_ITENS = ("Um item por linha:  Categoria | Nome | Preço | Descrição | foto\n"
               "Oficina: Nome | Preço mínimo | Preço máximo")


def ler_config():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except Exception:
        return {}


def salvar_config(c):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")


def abrir_pasta(p):
    if sys.platform.startswith("win"):
        os.startfile(p)  # noqa
    else:
        subprocess.Popen(["xdg-open", str(p)])


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerador de Demos · Grovan")
        self.geometry("1080x720")
        self.minsize(900, 600)
        self.configure(bg=FUNDO)
        self.cfg = ler_config()
        self.atual = None
        self.estilo()
        self.montar()
        if not self.site_ok():
            self.after(200, self.escolher_site)
        else:
            self.recarregar()

    # ---------------------------------------------------------- aparencia
    def estilo(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=FUNDO, font=("Segoe UI", 10))
        s.configure("Topo.TFrame", background=VERDE)
        s.configure("Topo.TLabel", background=VERDE, foreground="white", font=("Segoe UI Semibold", 14))
        s.configure("Sub.TLabel", background=VERDE, foreground="#CFE0D6")
        s.configure("Acao.TButton", background=BROTO, foreground="#1F3A0E", font=("Segoe UI Semibold", 10), padding=8)
        s.map("Acao.TButton", background=[("active", "#A6D14A")])
        s.configure("TButton", padding=7)

    def montar(self):
        topo = ttk.Frame(self, style="Topo.TFrame", padding=(16, 10))
        topo.pack(fill="x")
        ttk.Label(topo, text="Gerador de Demos", style="Topo.TLabel").pack(side="left")
        self.lbl_site = ttk.Label(topo, text="", style="Sub.TLabel")
        self.lbl_site.pack(side="left", padx=16)
        ttk.Button(topo, text="Trocar pasta do site", command=self.escolher_site).pack(side="right")

        corpo = ttk.Frame(self, padding=12)
        corpo.pack(fill="both", expand=True)
        esq = ttk.Frame(corpo)
        esq.pack(side="left", fill="y")
        ttk.Label(esq, text="Empresas").pack(anchor="w")
        self.lista = tk.Listbox(esq, width=34, activestyle="none", font=("Segoe UI", 10), relief="flat",
                                highlightthickness=1, highlightcolor=VERDE, selectbackground=VERDE)
        self.lista.pack(fill="y", expand=True, pady=6)
        self.lista.bind("<<ListboxSelect>>", lambda e: self.selecionar())
        for txt, cmd, st in [("+ Nova empresa", self.nova, "TButton"),
                             ("Gerar TODAS as demos", self.gerar_todas, "Acao.TButton"),
                             ("Abrir pasta das demos", self.abrir_demos, "TButton")]:
            ttk.Button(esq, text=txt, command=cmd, style=st).pack(fill="x", pady=2)

        dir_ = ttk.Frame(corpo, padding=(14, 0, 0, 0))
        dir_.pack(side="left", fill="both", expand=True)
        form = ttk.Frame(dir_)
        form.pack(fill="x")
        self.ent = {}
        for i, (k, rot) in enumerate(CAMPOS):
            r, c = divmod(i, 2)
            ttk.Label(form, text=rot).grid(row=r, column=c * 2, sticky="w", padx=(0, 6), pady=3)
            if k == "kit":
                w = ttk.Combobox(form, values=list(motor.KITS), state="readonly", width=30)
            else:
                w = ttk.Entry(form, width=34)
            w.grid(row=r, column=c * 2 + 1, sticky="we", pady=3, padx=(0, 14))
            self.ent[k] = w
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        ttk.Label(dir_, text="Horários (um por linha)").pack(anchor="w", pady=(8, 0))
        self.horarios = tk.Text(dir_, height=3, font=("Segoe UI", 10), relief="flat", highlightthickness=1)
        self.horarios.pack(fill="x")
        ttk.Label(dir_, text="Produtos / serviços").pack(anchor="w", pady=(8, 0))
        ttk.Label(dir_, text=AJUDA_ITENS, foreground="#4A524D").pack(anchor="w")
        self.itens = tk.Text(dir_, height=9, font=("Consolas", 10), relief="flat", highlightthickness=1)
        self.itens.pack(fill="both", expand=True)

        bt = ttk.Frame(dir_)
        bt.pack(fill="x", pady=8)
        ttk.Button(bt, text="Salvar", command=self.salvar).pack(side="left")
        ttk.Button(bt, text="Gerar e abrir esta demo", style="Acao.TButton", command=self.gerar_uma).pack(side="left", padx=6)
        ttk.Button(bt, text="Copiar mensagem do WhatsApp", command=self.copiar_msg).pack(side="left")
        self.status = ttk.Label(dir_, text="", foreground=VERDE)
        self.status.pack(anchor="w")

    # ------------------------------------------------------------ pastas
    def site_ok(self):
        p = self.cfg.get("site")
        return bool(p) and (Path(p) / "modelos").is_dir()

    def escolher_site(self):
        p = filedialog.askdirectory(title="Escolha a pasta Grovan-site (a que tem a pasta modelos)")
        if not p:
            if not self.site_ok():
                messagebox.showwarning("Pasta do site", "Sem a pasta do site eu não acho os kits.")
            return
        if not (Path(p) / "modelos").is_dir():
            messagebox.showerror("Pasta do site", "Essa pasta não tem a pasta 'modelos'. Escolha a Grovan-site.")
            return
        self.cfg["site"] = p
        salvar_config(self.cfg)
        self.recarregar()

    @property
    def site(self):
        return Path(self.cfg["site"])

    @property
    def pasta_emp(self):
        p = self.site / "_gerador-demos" / "empresas"
        p.mkdir(parents=True, exist_ok=True)
        return p

    def recarregar(self):
        self.lbl_site.config(text=str(self.site))
        self.emps = motor.carregar_empresas(self.pasta_emp)
        self.lista.delete(0, "end")
        for f, e in self.emps:
            self.lista.insert("end", ("⚠ " + f.stem) if "_erro" in e else f"{e.get('nome', f.stem)}  ·  {e.get('kit', '?')}")

    # ---------------------------------------------------------- formulario
    def selecionar(self):
        sel = self.lista.curselection()
        if not sel:
            return
        f, e = self.emps[sel[0]]
        if "_erro" in e:
            messagebox.showerror("Arquivo com erro", f"{f.name}\n\n{e['_erro']}")
            return
        self.atual = f
        self.preencher(e)

    def preencher(self, e):
        for k, w in self.ent.items():
            if k == "kit":
                w.set(e.get("kit", "loja"))
            else:
                w.delete(0, "end")
                w.insert(0, str(e.get(k, "")))
        self.horarios.delete("1.0", "end")
        self.horarios.insert("1.0", "\n".join(e.get("horarios", [])))
        self.itens.delete("1.0", "end")
        linhas = []
        for it in e.get("itens", []):
            if e.get("kit") == "oficina":
                linhas.append(f"{it['nome']} | {it.get('preco', '')} | {it.get('preco_max', '')}")
            else:
                linhas.append(" | ".join(str(x) for x in (it.get("cat", ""), it["nome"], it.get("preco", ""), it.get("desc", ""), it.get("foto", ""))).rstrip(" |"))
        self.itens.insert("1.0", "\n".join(linhas))
        self._extra = {k: v for k, v in e.items() if k in ("opcoes", "foto_capa", "combo", "slug")}
        self._itens_orig = e.get("itens", [])

    def ler_form(self):
        e = {k: w.get().strip() for k, w in self.ent.items() if w.get().strip()}
        e.update(getattr(self, "_extra", {}))
        e["horarios"] = [l.strip() for l in self.horarios.get("1.0", "end").splitlines() if l.strip()]
        itens, orig = [], {i["nome"]: i for i in getattr(self, "_itens_orig", [])}
        for l in self.itens.get("1.0", "end").splitlines():
            p = [x.strip() for x in l.split("|")]
            if not p[0]:
                continue
            def num(s):
                s = s.replace("R$", "").strip()
                if not s:
                    return 0
                if "," in s:
                    s = s.replace(".", "").replace(",", ".")
                return float(s)
            try:
                if e.get("kit") == "oficina":
                    it = {"nome": p[0], "preco": num(p[1] if len(p) > 1 else ""), "preco_max": num(p[2] if len(p) > 2 else "")}
                else:
                    p += [""] * 5
                    it = dict(orig.get(p[1], {}))
                    it.update({"cat": p[0], "nome": p[1], "preco": num(p[2]), "desc": p[3]})
                    if p[4]:
                        it["foto"] = p[4]
            except ValueError:
                raise ValueError(f"Preço inválido na linha: {l}")
            itens.append(it)
        e["itens"] = itens
        if not e.get("nome") or not e.get("kit"):
            raise ValueError("Preencha pelo menos o Kit e o Nome completo.")
        return e

    def nova(self):
        self.atual = None
        self.preencher({"kit": "loja"})
        self.lista.selection_clear(0, "end")
        self.status.config(text="Nova empresa: preencha e clique em Salvar.")

    def salvar(self):
        try:
            e = self.ler_form()
        except ValueError as x:
            messagebox.showerror("Falta algo", str(x))
            return None
        f = self.atual or self.pasta_emp / (motor.campos(e)["slug"] + ".json")
        f.write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
        self.atual = f
        self.recarregar()
        self.status.config(text=f"Salvo: {f.name}")
        return e

    # ------------------------------------------------------------- gerar
    def gerar_uma(self):
        e = self.salvar()
        if not e:
            return
        try:
            p, link, av = motor.gerar(self.site, e)
        except Exception as x:
            messagebox.showerror("Erro ao gerar", str(x))
            return
        self.ultimo = (p, link, e)
        self.status.config(text=f"Demo pronta: {p.parent.name}   ·   link depois de publicar: {link}")
        if av:
            messagebox.showwarning("Confira", "\n".join(av))
        webbrowser.open(p.as_uri())

    def gerar_todas(self):
        ok, erros = 0, []
        for f, e in motor.carregar_empresas(self.pasta_emp):
            if "_erro" in e:
                erros.append(f"{f.name}: {e['_erro']}")
                continue
            try:
                _, _, av = motor.gerar(self.site, e)
                ok += 1
                erros += [f"{f.stem}: {a}" for a in av]
            except Exception as x:
                erros.append(f"{f.name}: {x}")
        messagebox.showinfo("Pronto", f"{ok} demos geradas em demos/." + ("\n\nAvisos:\n" + "\n".join(erros) if erros else ""))

    def copiar_msg(self):
        try:
            e = self.ler_form()
        except ValueError as x:
            messagebox.showerror("Falta algo", str(x))
            return
        d = motor.campos(e)
        txt = motor.mensagem(d, f"https://grovan.com.br/demos/{d['slug']}/")
        self.clipboard_clear()
        self.clipboard_append(txt)
        self.status.config(text="Mensagem copiada. É só colar no WhatsApp.")

    def abrir_demos(self):
        p = self.site / "demos"
        p.mkdir(exist_ok=True)
        abrir_pasta(p)


if __name__ == "__main__":
    if "--todas" in sys.argv and len(sys.argv) > 2:
        site = sys.argv[sys.argv.index("--todas") + 1]
        for f, e in motor.carregar_empresas(Path(site) / "_gerador-demos" / "empresas"):
            print(f.stem, motor.gerar(site, e)[1])
    else:
        App().mainloop()
