import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import unicodedata
import re

# Paleta de cores (Estilo Técnico / Retrô Anos 2000)
COR_FUNDO_JANELA = "#DCE4EE"
COR_PAINEL_LATERAL = "#EBF0F5"
COR_BARRA_TITULO = "#3B5B8C"
COR_SELECAO = "#7B9EC7"
COR_BORDA = "#9AAEC9"
COR_TEXTO = "#1E293B"
COR_BRANCO = "#FFFFFF"

# Cores de marcação de texto
CORES_MARCACAO = {
    "amarelo": "#FEF08A",
    "verde": "#BBF7D0",
    "azul": "#BAE6FD"
}

# Mapa oficial de siglas para nomes completos em português
NOMES_LIVROS = {
    "gn": "Gênesis", "ex": "Êxodo", "lv": "Levítico", "nm": "Números", "dt": "Deuteronômio",
    "js": "Josué", "jz": "Juízes", "rt": "Rute", "1sm": "1 Samuel", "2sm": "2 Samuel",
    "1rs": "1 Reis", "2rs": "2 Reis", "1cr": "1 Crônicas", "2cr": "2 Crônicas",
    "ed": "Esdras", "ne": "Neemias", "et": "Ester", "job": "Jó", "jó": "Jó", "sl": "Salmos",
    "pv": "Provérbios", "ec": "Eclesiastes", "ct": "Cânticos", "is": "Isaías",
    "jr": "Jeremias", "lm": "Lamentações", "ez": "Ezequiel", "dn": "Daniel",
    "os": "Oséias", "jl": "Joel", "am": "Amós", "ob": "Obadias", "jn": "Jonas",
    "mq": "Miquéias", "na": "Naum", "hc": "Habacuque", "sf": "Sofonias",
    "ag": "Ageu", "zc": "Zacarias", "ml": "Malaquias", "mt": "Mateus", "mc": "Marcos",
    "lc": "Lucas", "jo": "João", "at": "Atos", "rm": "Romanos", "1co": "1 Coríntios",
    "2co": "2 Coríntios", "gl": "Gálatas", "ef": "Efésios", "fp": "Filipenses",
    "cl": "Colossenses", "1ts": "1 Tessalonicenses", "2ts": "2 Tessalonicenses",
    "1tm": "1 Timóteo", "2tm": "2 Timóteo", "tt": "Tito", "fm": "Filemom",
    "hb": "Hebreus", "tg": "Tiago", "1pe": "1 Pedro", "2pe": "2 Pedro",
    "1jo": "1 João", "2jo": "2 João", "3jo": "3 João", "jd": "Judas", "ap": "Apocalipse"
}

TRADUCOES_DISPONIVEIS = {
    "Almeida 1911": "alm1911.json",
    "Bíblia Livre": "blivre.json"
}

INFO_DIREITOS_AUTORAIS = {
    "Almeida 1911": (
        "Bíblia Sagrada — Tradução de João Ferreira de Almeida (Edição de 1911)\n"
        "Status: Domínio Público (obra clássica com mais de 70 anos de publicação).\n"
        "Uso livre para leitura, estudo, cópia e distribuição sem fins restritivos."
    ),
    "Bíblia Livre": (
        "Bíblia Livre (BLIVRE) — Tradução por Diego Santos, Mario Sérgio e colaboradores.\n"
        "Licença: Creative Commons Atribuição 3.0 Brasil (CC BY 3.0 BR).\n"
        "Fonte oficial: sites.google.com/site/biblialivre — Permitido copiar, distribuir e adaptar, "
        "desde que mantidos os créditos aos autores."
    )
}

def remover_acentos(texto):
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower())
        if unicodedata.category(c) != "Mn"
    )

class AppBibliaOS:
    def __init__(self, root):
        self.root = root
        self.root.title("BíbliaOS — Leitura e Estudo")
        self.root.geometry("1040x720")
        self.root.configure(bg=COR_FUNDO_JANELA)

        # Pasta onde o script está salvo
        self.diretorio_base = os.path.dirname(os.path.abspath(__file__))
        os.makedirs(os.path.expanduser("~/.local/share/bibliaos"), exist_ok=True); self.arquivo_dados_usuario = os.path.expanduser("~/.local/share/bibliaos/meus_estudos.json")

        # Estado do aplicativo
        self.biblias_carregadas = {}
        self.traducao_atual = "Almeida 1911"
        self.livro_idx = 0
        self.capitulo_idx = 0
        self.tamanho_fonte = 13
        self.dados_usuario = {"marcacoes": {}, "anotacoes": {}}

        self.carregar_dados_usuario()
        self.carregar_traducoes()
        self.construir_interface()
        self.atualizar_lista_livros()
        self.exibir_capitulo()

    def carregar_traducoes(self):
        for nome, arquivo in TRADUCOES_DISPONIVEIS.items():
            caminho = os.path.join(self.diretorio_base, arquivo)
            if os.path.exists(caminho):
                try:
                    with open(caminho, "r", encoding="utf-8-sig") as f:
                        self.biblias_carregadas[nome] = json.load(f)
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao ler {arquivo}: {e}")

        if not self.biblias_carregadas:
            messagebox.showwarning(
                "Arquivos não encontrados",
                "Coloque os arquivos alm1911.json e blivre.json na mesma pasta deste programa."
            )
            self.biblias_carregadas["Exemplo"] = [{"abbrev": "gn", "chapters": [["No princípio criou Deus os céus e a terra."]]}]
            self.traducao_atual = "Exemplo"
        else:
            self.traducao_atual = list(self.biblias_carregadas.keys())[0]

    def carregar_dados_usuario(self):
        if os.path.exists(self.arquivo_dados_usuario):
            try:
                with open(self.arquivo_dados_usuario, "r", encoding="utf-8") as f:
                    self.dados_usuario = json.load(f)
            except Exception:
                pass

    def salvar_dados_usuario(self):
        try:
            with open(self.arquivo_dados_usuario, "w", encoding="utf-8") as f:
                json.dump(self.dados_usuario, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Erro ao salvar", f"Não foi possível salvar seus dados: {e}")

    def obter_nome_livro(self, livro_obj):
        if "name" in livro_obj and livro_obj["name"]:
            return livro_obj["name"]
        sigla = livro_obj.get("abbrev", "").lower()
        return NOMES_LIVROS.get(sigla, sigla.upper())

    def construir_interface(self):
        # Barra superior estilo sistema operacional clássico
        barra_topo = tk.Frame(self.root, bg=COR_BARRA_TITULO, height=38, relief="raised", bd=1)
        barra_topo.pack(fill="x", side="top")

        lbl_titulo = tk.Label(
            barra_topo, text="  Aplicações  |  Bíblia Sagrada (Edição Técnica)",
            bg=COR_BARRA_TITULO, fg=COR_BRANCO, font=("Sans", 10, "bold")
        )
        lbl_titulo.pack(side="left", pady=6)

        # Barra de busca no topo direito
        frame_busca = tk.Frame(barra_topo, bg=COR_BARRA_TITULO)
        frame_busca.pack(side="right", padx=10, pady=4)

        self.entrada_busca = tk.Entry(frame_busca, width=26, font=("Sans", 10), bd=1, relief="sunken")
        self.entrada_busca.pack(side="left", padx=(0, 4))
        self.entrada_busca.bind("<Return>", lambda e: self.buscar_na_biblia())

        btn_buscar = tk.Button(
            frame_busca, text="🔍 Buscar", command=self.buscar_na_biblia,
            bg=COR_PAINEL_LATERAL, fg=COR_TEXTO, font=("Sans", 9, "bold"), relief="raised", bd=1
        )
        btn_buscar.pack(side="left")

        # --- BARRA INFERIOR (Status, Direitos Autorais e Backup) ---
        # Empacotada antes do container central para nunca ficar escondida em telas menores
        barra_inferior = tk.Frame(self.root, bg=COR_FUNDO_JANELA, height=32)
        barra_inferior.pack(fill="x", side="bottom", padx=10, pady=(2, 6))

        tk.Label(
            barra_inferior, text="Dica: Clique em qualquer versículo para destacar com cores.",
            bg=COR_FUNDO_JANELA, fg=COR_TEXTO, font=("Sans", 9, "italic")
        ).pack(side="left")

        btn_direitos = tk.Button(
            barra_inferior, text="© Direitos Autorais", command=self.exibir_direitos_autorais,
            bg=COR_PAINEL_LATERAL, fg=COR_TEXTO, font=("Sans", 9), relief="raised", bd=1, padx=8
        )
        btn_direitos.pack(side="right", padx=4)

        btn_restaurar = tk.Button(
            barra_inferior, text="Restaurar Backup", command=self.restaurar_backup,
            bg=COR_PAINEL_LATERAL, fg=COR_TEXTO, font=("Sans", 9), relief="raised", bd=1, padx=8
        )
        btn_restaurar.pack(side="right", padx=4)

        btn_backup = tk.Button(
            barra_inferior, text="Fazer Backup", command=self.fazer_backup,
            bg=COR_PAINEL_LATERAL, fg=COR_TEXTO, font=("Sans", 9), relief="raised", bd=1, padx=8
        )
        btn_backup.pack(side="right", padx=4)

        # Container principal
        container = tk.Frame(self.root, bg=COR_FUNDO_JANELA, bd=2, relief="groove")
        container.pack(fill="both", expand=True, padx=10, pady=(8, 4))

        # --- PAINEL ESQUERDO: Tradução e Livros ---
        painel_esq = tk.Frame(container, bg=COR_PAINEL_LATERAL, width=230, bd=2, relief="sunken")
        painel_esq.pack(fill="y", side="left", padx=(6, 4), pady=6)
        painel_esq.pack_propagate(False)

        tk.Label(
            painel_esq, text="Versão / Tradução", bg=COR_BARRA_TITULO,
            fg=COR_BRANCO, font=("Sans", 9, "bold"), anchor="w", padx=8, pady=4
        ).pack(fill="x")

        self.combo_traducao = ttk.Combobox(
            painel_esq, values=list(self.biblias_carregadas.keys()), state="readonly", font=("Sans", 10)
        )
        self.combo_traducao.set(self.traducao_atual)
        self.combo_traducao.pack(fill="x", padx=6, pady=6)
        self.combo_traducao.bind("<<ComboboxSelected>>", self.ao_trocar_traducao)

        tk.Label(
            painel_esq, text="Livros da Bíblia", bg=COR_BARRA_TITULO,
            fg=COR_BRANCO, font=("Sans", 9, "bold"), anchor="w", padx=8, pady=4
        ).pack(fill="x")

        frame_lista = tk.Frame(painel_esq, bg=COR_PAINEL_LATERAL)
        frame_lista.pack(fill="both", expand=True, padx=4, pady=4)

        scroll_livros = tk.Scrollbar(frame_lista)
        scroll_livros.pack(side="right", fill="y")

        self.lista_livros = tk.Listbox(
            frame_lista, bg=COR_PAINEL_LATERAL, fg=COR_TEXTO,
            selectbackground=COR_SELECAO, selectforeground=COR_BRANCO,
            font=("Sans", 10), bd=0, highlightthickness=0, yscrollcommand=scroll_livros.set
        )
        self.lista_livros.pack(fill="both", expand=True)
        scroll_livros.config(command=self.lista_livros.yview)
        self.lista_livros.bind("<<ListboxSelect>>", self.ao_selecionar_livro)

        # --- PAINEL DIREITO: Leitura e Anotações ---
        painel_dir = tk.Frame(container, bg=COR_BRANCO, bd=2, relief="sunken")
        painel_dir.pack(fill="both", expand=True, side="right", padx=(4, 6), pady=6)

        # Cabeçalho de controles (Capítulo, Navegação, Fonte)
        barra_controles = tk.Frame(painel_dir, bg="#EDF2F7", relief="raised", bd=1, pady=5, padx=8)
        barra_controles.pack(fill="x", side="top")

        self.lbl_capitulo_atual = tk.Label(
            barra_controles, text="Gênesis 1", bg="#EDF2F7", fg=COR_BARRA_TITULO, font=("Sans", 11, "bold")
        )
        self.lbl_capitulo_atual.pack(side="left")

        # Seletor rápido de capítulo
        tk.Label(barra_controles, text="  Cap:", bg="#EDF2F7", fg=COR_TEXTO, font=("Sans", 9)).pack(side="left", padx=(10, 2))
        self.combo_capitulo = ttk.Combobox(barra_controles, width=5, state="readonly", font=("Sans", 9))
        self.combo_capitulo.pack(side="left")
        self.combo_capitulo.bind("<<ComboboxSelected>>", self.ao_selecionar_capitulo_combo)

        # Controles à direita (Fonte e Anterior/Próximo)
        btn_proximo = tk.Button(barra_controles, text="Próximo >", command=self.proximo_capitulo, font=("Sans", 9), bg=COR_PAINEL_LATERAL)
        btn_proximo.pack(side="right", padx=2)

        btn_anterior = tk.Button(barra_controles, text="< Anterior", command=self.capitulo_anterior, font=("Sans", 9), bg=COR_PAINEL_LATERAL)
        btn_anterior.pack(side="right", padx=2)

        btn_fonte_mais = tk.Button(barra_controles, text="A+", command=self.aumentar_fonte, font=("Sans", 9, "bold"), width=3, bg=COR_PAINEL_LATERAL)
        btn_fonte_mais.pack(side="right", padx=(8, 2))

        btn_fonte_menos = tk.Button(barra_controles, text="A-", command=self.diminuir_fonte, font=("Sans", 9, "bold"), width=3, bg=COR_PAINEL_LATERAL)
        btn_fonte_menos.pack(side="right", padx=2)

        # --- ÁREA DE ANOTAÇÕES PESSOAIS (Empacotada na base do painel direito antes do texto) ---
        frame_notas = tk.Frame(painel_dir, bg=COR_PAINEL_LATERAL, height=130, bd=1, relief="raised")
        frame_notas.pack(fill="x", side="bottom")
        frame_notas.pack_propagate(False)

        topo_notas = tk.Frame(frame_notas, bg=COR_BARRA_TITULO)
        topo_notas.pack(fill="x")

        self.lbl_titulo_nota = tk.Label(
            topo_notas, text="  📝 Anotações Pessoais — Gênesis 1 (salvas automaticamente)",
            bg=COR_BARRA_TITULO, fg=COR_BRANCO, font=("Sans", 8, "bold"), pady=3
        )
        self.lbl_titulo_nota.pack(side="left")

        btn_ver_todas_notas = tk.Button(
            topo_notas, text="Ver Todas as Notas", command=self.abrir_todas_anotacoes,
            bg=COR_PAINEL_LATERAL, fg=COR_TEXTO, font=("Sans", 8, "bold"), relief="flat", padx=6
        )
        btn_ver_todas_notas.pack(side="right", padx=4, pady=1)

        frame_texto_nota = tk.Frame(frame_notas, bg="#FFFDF7")
        frame_texto_nota.pack(fill="both", expand=True)

        scroll_nota = tk.Scrollbar(frame_texto_nota)
        scroll_nota.pack(side="right", fill="y")

        self.texto_anotacao = tk.Text(
            frame_texto_nota, wrap="word", bg="#FFFDF7", fg=COR_TEXTO,
            font=("Sans", 10), padx=10, pady=6, bd=0, yscrollcommand=scroll_nota.set
        )
        self.texto_anotacao.pack(fill="both", expand=True)
        scroll_nota.config(command=self.texto_anotacao.yview)
        self.texto_anotacao.bind("<KeyRelease>", self.ao_digitar_anotacao)

        # --- ÁREA DO TEXTO BÍBLICO ---
        frame_texto = tk.Frame(painel_dir, bg=COR_BRANCO)
        frame_texto.pack(fill="both", expand=True, padx=2, pady=2)

        scroll_texto = tk.Scrollbar(frame_texto)
        scroll_texto.pack(side="right", fill="y")

        self.area_leitura = tk.Text(
            frame_texto, wrap="word", bg=COR_BRANCO, fg=COR_TEXTO,
            font=("Serif", self.tamanho_fonte), padx=18, pady=14, bd=0,
            yscrollcommand=scroll_texto.set, spacing3=8, cursor="hand2"
        )
        self.area_leitura.pack(fill="both", expand=True)
        scroll_texto.config(command=self.area_leitura.yview)

        # Configura cores de marcação no widget de texto
        for nome_cor, hex_cor in CORES_MARCACAO.items():
            self.area_leitura.tag_configure(f"cor_{nome_cor}", background=hex_cor)

    def atualizar_lista_livros(self):
        self.lista_livros.delete(0, tk.END)
        biblia = self.biblias_carregadas[self.traducao_atual]
        for livro in biblia:
            nome = self.obter_nome_livro(livro)
            self.lista_livros.insert(tk.END, f" • {nome}")
        self.lista_livros.selection_set(self.livro_idx)
        self.lista_livros.see(self.livro_idx)

    def exibir_capitulo(self):
        biblia = self.biblias_carregadas[self.traducao_atual]
        livro_obj = biblia[self.livro_idx]
        nome_livro = self.obter_nome_livro(livro_obj)
        capitulos = livro_obj["chapters"]

        if self.capitulo_idx >= len(capitulos):
            self.capitulo_idx = 0

        versiculos = capitulos[self.capitulo_idx]
        num_cap = self.capitulo_idx + 1

        # Atualiza cabeçalho, seletor de capítulos e título das anotações
        self.lbl_capitulo_atual.config(text=f"{nome_livro} — Capítulo {num_cap}")
        self.lbl_titulo_nota.config(text=f"  📝 Anotações Pessoais — {nome_livro} {num_cap} (salvas automaticamente)")
        self.combo_capitulo["values"] = [str(i + 1) for i in range(len(capitulos))]
        self.combo_capitulo.set(str(num_cap))

        # Preenche versículos
        self.area_leitura.config(state="normal", font=("Serif", self.tamanho_fonte))
        self.area_leitura.delete("1.0", tk.END)

        chave_cap = f"{self.livro_idx}_{self.capitulo_idx}"
        marcacoes_cap = self.dados_usuario["marcacoes"].get(chave_cap, {})

        for idx_v, texto_v in enumerate(versiculos):
            num_v = idx_v + 1
            tag_verso = f"verso_{num_v}"
            cor_salva = marcacoes_cap.get(str(num_v))

            tags_aplicar = [tag_verso]
            if cor_salva:
                tags_aplicar.append(f"cor_{cor_salva}")

            self.area_leitura.insert(tk.END, f"{num_v}  {texto_v}\n", tuple(tags_aplicar))
            self.area_leitura.tag_bind(
                tag_verso, "<Button-1>",
                lambda e, v=num_v: self.abrir_menu_marcacao(e, v)
            )

        self.area_leitura.config(state="disabled")

        # Carrega anotação do capítulo
        self.texto_anotacao.delete("1.0", tk.END)
        nota_salva = self.dados_usuario["anotacoes"].get(chave_cap, "")
        self.texto_anotacao.insert("1.0", nota_salva)

    def abrir_menu_marcacao(self, evento, num_versiculo):
        menu = tk.Menu(self.root, tearoff=0, font=("Sans", 9))
        menu.add_command(label=f"Versículo {num_versiculo} — Marcar Amarelo", command=lambda: self.aplicar_marcacao(num_versiculo, "amarelo"))
        menu.add_command(label=f"Versículo {num_versiculo} — Marcar Verde", command=lambda: self.aplicar_marcacao(num_versiculo, "verde"))
        menu.add_command(label=f"Versículo {num_versiculo} — Marcar Azul", command=lambda: self.aplicar_marcacao(num_versiculo, "azul"))
        menu.add_separator()
        menu.add_command(label="Remover Marcação", command=lambda: self.aplicar_marcacao(num_versiculo, None))
        menu.tk_popup(evento.x_root, evento.y_root)

    def aplicar_marcacao(self, num_versiculo, cor):
        chave_cap = f"{self.livro_idx}_{self.capitulo_idx}"
        if chave_cap not in self.dados_usuario["marcacoes"]:
            self.dados_usuario["marcacoes"][chave_cap] = {}

        if cor is None:
            self.dados_usuario["marcacoes"][chave_cap].pop(str(num_versiculo), None)
        else:
            self.dados_usuario["marcacoes"][chave_cap][str(num_versiculo)] = cor

        self.salvar_dados_usuario()
        self.exibir_capitulo()

    def ao_digitar_anotacao(self, evento):
        chave_cap = f"{self.livro_idx}_{self.capitulo_idx}"
        texto = self.texto_anotacao.get("1.0", "end-1c")
        if texto.strip():
            self.dados_usuario["anotacoes"][chave_cap] = texto
        else:
            self.dados_usuario["anotacoes"].pop(chave_cap, None)
        self.salvar_dados_usuario()

    def abrir_todas_anotacoes(self):
        notas = self.dados_usuario.get("anotacoes", {})
        if not notas:
            messagebox.showinfo("Anotações Pessoais", "Você ainda não escreveu nenhuma anotação em nenhum capítulo.")
            return

        jan_notas = tk.Toplevel(self.root)
        jan_notas.title("Minhas Anotações Pessoais")
        jan_notas.geometry("650x450")
        jan_notas.configure(bg=COR_FUNDO_JANELA)

        tk.Label(
            jan_notas, text="Capítulos com anotações salvas (Clique duplo para ir ao capítulo):",
            bg=COR_BARRA_TITULO, fg=COR_BRANCO, font=("Sans", 9, "bold"), anchor="w", padx=10, pady=6
        ).pack(fill="x")

        frame_lista = tk.Frame(jan_notas, bg=COR_BRANCO)
        frame_lista.pack(fill="both", expand=True, padx=8, pady=8)

        scroll = tk.Scrollbar(frame_lista)
        scroll.pack(side="right", fill="y")

        lista = tk.Listbox(frame_lista, font=("Sans", 10), yscrollcommand=scroll.set, selectbackground=COR_SELECAO)
        lista.pack(fill="both", expand=True)
        scroll.config(command=lista.yview)

        biblia = self.biblias_carregadas[self.traducao_atual]
        chaves_ordenadas = sorted(notas.keys(), key=lambda x: [int(i) for i in x.split("_")])

        for chave in chaves_ordenadas:
            l_idx, c_idx = [int(i) for i in chave.split("_")]
            nome_livro = self.obter_nome_livro(biblia[l_idx]) if l_idx < len(biblia) else f"Livro {l_idx+1}"
            resumo = notas[chave].replace("\n", " ")[:80]
            lista.insert(tk.END, f"{nome_livro} {c_idx+1} — {resumo}")

        def ir_para_nota(evento):
            sel = lista.curselection()
            if not sel:
                return
            l_idx, c_idx = [int(i) for i in chaves_ordenadas[sel[0]].split("_")]
            self.livro_idx = l_idx
            self.capitulo_idx = c_idx
            self.atualizar_lista_livros()
            self.exibir_capitulo()
            jan_notas.destroy()

        lista.bind("<Double-Button-1>", ir_para_nota)

    def exibir_direitos_autorais(self):
        jan_dir = tk.Toplevel(self.root)
        jan_dir.title("Direitos Autorais e Licenças das Traduções")
        jan_dir.geometry("620x420")
        jan_dir.configure(bg=COR_FUNDO_JANELA)

        tk.Label(
            jan_dir, text="  Informações de Direitos Autorais e Licenças de Uso",
            bg=COR_BARRA_TITULO, fg=COR_BRANCO, font=("Sans", 10, "bold"), anchor="w", pady=8
        ).pack(fill="x")

        frame_txt = tk.Frame(jan_dir, bg=COR_BRANCO, bd=2, relief="sunken")
        frame_txt.pack(fill="both", expand=True, padx=10, pady=10)

        txt = tk.Text(frame_txt, wrap="word", bg=COR_BRANCO, fg=COR_TEXTO, font=("Sans", 10), padx=14, pady=12, bd=0)
        txt.pack(fill="both", expand=True)

        txt.tag_configure("titulo", font=("Sans", 10, "bold"), foreground=COR_BARRA_TITULO)

        for nome_trad, detalhes in INFO_DIREITOS_AUTORAIS.items():
            txt.insert(tk.END, f"• {nome_trad}\n", "titulo")
            txt.insert(tk.END, f"{detalhes}\n\n")

        txt.insert(tk.END, "• Sobre o Aplicativo BíbliaOS\n", "titulo")
        txt.insert(tk.END, "Interface desenvolvida para leitura e estudo pessoal offline no Linux Mint.")
        txt.config(state="disabled")

        tk.Button(
            jan_dir, text="Fechar", command=jan_dir.destroy,
            bg=COR_PAINEL_LATERAL, fg=COR_TEXTO, font=("Sans", 9, "bold"), padx=16, pady=4
        ).pack(pady=(0, 10))

    def ao_trocar_traducao(self, evento):
        self.traducao_atual = self.combo_traducao.get()
        self.atualizar_lista_livros()
        self.exibir_capitulo()

    def ao_selecionar_livro(self, evento):
        selecao = self.lista_livros.curselection()
        if not selecao:
            return
        self.livro_idx = selecao[0]
        self.capitulo_idx = 0
        self.exibir_capitulo()

    def ao_selecionar_capitulo_combo(self, evento):
        self.capitulo_idx = int(self.combo_capitulo.get()) - 1
        self.exibir_capitulo()

    def proximo_capitulo(self):
        biblia = self.biblias_carregadas[self.traducao_atual]
        total_caps = len(biblia[self.livro_idx]["chapters"])
        if self.capitulo_idx + 1 < total_caps:
            self.capitulo_idx += 1
        elif self.livro_idx + 1 < len(biblia):
            self.livro_idx += 1
            self.capitulo_idx = 0
            self.atualizar_lista_livros()
        self.exibir_capitulo()

    def capitulo_anterior(self):
        biblia = self.biblias_carregadas[self.traducao_atual]
        if self.capitulo_idx > 0:
            self.capitulo_idx -= 1
        elif self.livro_idx > 0:
            self.livro_idx -= 1
            self.capitulo_idx = len(biblia[self.livro_idx]["chapters"]) - 1
            self.atualizar_lista_livros()
        self.exibir_capitulo()

    def aumentar_fonte(self):
        if self.tamanho_fonte < 28:
            self.tamanho_fonte += 2
            self.exibir_capitulo()

    def diminuir_fonte(self):
        if self.tamanho_fonte > 9:
            self.tamanho_fonte -= 2
            self.exibir_capitulo()

    def buscar_na_biblia(self):
        termo = self.entrada_busca.get().strip()
        if len(termo) < 2:
            messagebox.showinfo("Busca", "Digite pelo menos 2 letras para buscar.")
            return

        termo_limpo = remover_acentos(termo)
        padrao = re.compile(rf"\b{re.escape(termo_limpo)}\b")
        biblia = self.biblias_carregadas[self.traducao_atual]
        resultados = []

        for l_idx, livro in enumerate(biblia):
            nome_livro = self.obter_nome_livro(livro)
            for c_idx, capitulo in enumerate(livro["chapters"]):
                for v_idx, versiculo in enumerate(capitulo):
                    if padrao.search(remover_acentos(versiculo)):
                        resultados.append((l_idx, c_idx, f"{nome_livro} {c_idx+1}:{v_idx+1} — {versiculo}"))

        jan_busca = tk.Toplevel(self.root)
        jan_busca.title(f"Resultados para '{termo}' ({len(resultados)} encontrados)")
        jan_busca.geometry("700x450")
        jan_busca.configure(bg=COR_FUNDO_JANELA)

        tk.Label(
            jan_busca, text=f"Encontrados {len(resultados)} versículos em {self.traducao_atual} (Clique duplo para abrir):",
            bg=COR_BARRA_TITULO, fg=COR_BRANCO, font=("Sans", 9, "bold"), anchor="w", padx=10, pady=6
        ).pack(fill="x")

        frame_res = tk.Frame(jan_busca, bg=COR_BRANCO)
        frame_res.pack(fill="both", expand=True, padx=8, pady=8)

        scroll_res = tk.Scrollbar(frame_res)
        scroll_res.pack(side="right", fill="y")

        lista_res = tk.Listbox(frame_res, font=("Sans", 10), yscrollcommand=scroll_res.set, selectbackground=COR_SELECAO)
        lista_res.pack(fill="both", expand=True)
        scroll_res.config(command=lista_res.yview)

        for _, _, texto_item in resultados[:500]:
            lista_res.insert(tk.END, texto_item)

        def ir_para_resultado(evento):
            sel = lista_res.curselection()
            if not sel:
                return
            l_idx, c_idx, _ = resultados[sel[0]]
            self.livro_idx = l_idx
            self.capitulo_idx = c_idx
            self.atualizar_lista_livros()
            self.exibir_capitulo()
            jan_busca.destroy()

        lista_res.bind("<Double-Button-1>", ir_para_resultado)

    def fazer_backup(self):
        caminho = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("Arquivo JSON", "*.json")],
            initialfile="backup_estudos_biblia.json",
            title="Salvar Backup das Marcações e Notas"
        )
        if caminho:
            try:
                with open(caminho, "w", encoding="utf-8") as f:
                    json.dump(self.dados_usuario, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Backup Concluído", "Suas marcações e anotações foram salvas com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao criar backup: {e}")

    def restaurar_backup(self):
        caminho = filedialog.askopenfilename(
            filetypes=[("Arquivo JSON", "*.json")],
            title="Selecionar Arquivo de Backup"
        )
        if caminho:
            try:
                with open(caminho, "r", encoding="utf-8") as f:
                    dados = json.load(f)
                if "marcacoes" in dados and "anotacoes" in dados:
                    self.dados_usuario = dados
                    self.salvar_dados_usuario()
                    self.exibir_capitulo()
                    messagebox.showinfo("Restaurado", "Backup restaurado com sucesso!")
                else:
                    messagebox.showwarning("Arquivo Inválido", "Este arquivo não parece ser um backup válido do BíbliaOS.")
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao restaurar backup: {e}")

if __name__ == "__main__":
    janela = tk.Tk()
    app = AppBibliaOS(janela)
    janela.mainloop()
