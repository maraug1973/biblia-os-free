# 📖 BíbliaOS — Leitura e Estudo

Aplicativo desktop leve e 100% offline para leitura, busca e estudo pessoal da Bíblia Sagrada, desenvolvido em Python (`tkinter`) com interface clássica inspirada nos ambientes desktop dos anos 2000.

## ✨ Funcionalidades

- **Múltiplas Traduções Livres:** Alternância instantânea entre **Almeida 1911** (Domínio Público) e **Bíblia Livre** (CC BY 3.0 BR).
- **Busca por Palavra Exata:** Pesquisa rápida em toda a Bíblia ignorando acentos e maiúsculas, mas respeitando os limites exatos da palavra.
- **Marcação de Versículos:** Clique em qualquer versículo para destacar com cores (amarelo, verde ou azul).
- **Anotações Pessoais por Capítulo:** Bloco de notas integrado que salva automaticamente seus estudos em `~/.local/share/bibliaos/meus_estudos.json`.
- **Backup e Restauração:** Exporte e importe suas marcações e anotações em formato `.json` a qualquer momento.
- **Controle de Leitura:** Ajuste rápido do tamanho da fonte (`A-` / `A+`) e navegação ágil entre livros e capítulos.

## 💻 Instalação no Linux Mint / Ubuntu / Debian

### Via Pacote `.deb` (Recomendado)
1. Baixe o arquivo `bibliaos_1.0.0_all.deb` na seção **Releases** deste repositório.
2. Dê um duplo clique no arquivo para instalar pelo instalador gráfico do sistema, ou instale via terminal:
   ```bash
   sudo apt install ./bibliaos_1.0.0_all.deb
   ```
3. Após instalado, abra o **BíbliaOS** pelo Menu de Aplicativos (categoria *Educação* / *Escritório*) ou digite `bibliaos` no terminal.

### Executando direto pelo código-fonte
Certifique-se de ter o Python 3 e o Tkinter instalados:
```bash
sudo apt install python3 python3-tk
git clone https://github.com
cd biblia-os-free
python3 biblia.py
```

## 📦 Gerando o pacote `.deb` manualmente
Caso modifique o código-fonte e queira gerar um novo instalador `.deb`:
```bash
chmod +x criar_pacote_deb.sh
./criar_pacote_deb.sh
```

## 📜 Direitos Autorais e Licenças

- **Código-fonte do BíbliaOS:** Distribuído sob a licença **MIT** (veja o arquivo `LICENSE`).
- **Almeida 1911 (`alm1911.json`):** Obra em **Domínio Público**.
- **Bíblia Livre (`blivre.json`):** Tradução por Diego Santos, Mario Sérgio e colaboradores, licenciada sob **Creative Commons Atribuição 3.0 Brasil (CC BY 3.0 BR)** — Fonte oficial: [://google.com](https://://google.com).
