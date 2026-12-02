#!/bin/bash
set -e

echo "=== Iniciando empacotamento do BíbliaOS (.deb) ==="

ORIGEM="/home/marcelo/Documentos/BibliaOS"
PKG_DIR="/tmp/bibliaos_build"

# Verifica se os arquivos existem na pasta original
if [ ! -f "$ORIGEM/biblia.py" ]; then
    echo "ERRO: Arquivo biblia.py não encontrado em $ORIGEM"
    exit 1
fi

# Limpa construção anterior se existir
rm -rf "$PKG_DIR"

# Cria estrutura padrão de pacotes Debian/Ubuntu/Mint
mkdir -p "$PKG_DIR/DEBIAN"
mkdir -p "$PKG_DIR/usr/share/bibliaos"
mkdir -p "$PKG_DIR/usr/bin"
mkdir -p "$PKG_DIR/usr/share/applications"

# Copia o programa e as traduções para diretório protegido do sistema
cp "$ORIGEM/biblia.py" "$PKG_DIR/usr/share/bibliaos/"
cp "$ORIGEM"/*.json "$PKG_DIR/usr/share/bibliaos/" 2>/dev/null || true
# Remove arquivo de estudo pessoal da pasta do sistema caso exista lá
rm -f "$PKG_DIR/usr/share/bibliaos/meus_estudos.json"

# Cria o comando executável global 'bibliaos'
cat << 'EOF' > "$PKG_DIR/usr/bin/bibliaos"
#!/bin/bash
exec python3 /usr/share/bibliaos/biblia.py "$@"
EOF
chmod +x "$PKG_DIR/usr/bin/bibliaos"

# Cria o atalho oficial no Menu do Sistema
cat << 'EOF' > "$PKG_DIR/usr/share/applications/bibliaos.desktop"
[Desktop Entry]
Name=BíbliaOS
Comment=Leitura e Estudo da Bíblia Sagrada
Exec=bibliaos
Icon=accessories-dictionary
Terminal=false
Type=Application
Categories=Education;Office;
EOF

# Cria o arquivo de controle do pacote .deb (inclui dependência automática do python3-tk)
cat << 'EOF' > "$PKG_DIR/DEBIAN/control"
Package: bibliaos
Version: 1.0.0
Section: education
Priority: optional
Architecture: all
Depends: python3, python3-tk
Maintainer: Marcelo <marcelo@localhost>
Description: BíbliaOS - Leitura e Estudo da Bíblia Sagrada
 Aplicativo desktop offline para leitura, busca, marcação de versículos
 e anotações pessoais em múltiplas traduções da Bíblia.
EOF

# Ajusta permissões exigidas pelo dpkg-deb
chmod 755 "$PKG_DIR/DEBIAN"
chmod 644 "$PKG_DIR/DEBIAN/control"
chmod 755 "$PKG_DIR/usr/share/bibliaos/biblia.py"
chmod 644 "$PKG_DIR/usr/share/bibliaos/"*.json 2>/dev/null || true

# Gera o pacote .deb dentro da pasta Documentos/BibliaOS
SAIDA="$ORIGEM/bibliaos_1.0.0_all.deb"
dpkg-deb --build "$PKG_DIR" "$SAIDA"

# Limpa pasta temporária
rm -rf "$PKG_DIR"

echo ""
echo "SUCESSO! Pacote criado em: $SAIDA"
echo "Basta dar dois cliques nele pelo gerenciador de arquivos para instalar!"
