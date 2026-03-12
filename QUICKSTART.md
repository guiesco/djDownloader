# 🚀 Quick Start Guide

## Instalação Rápida (5 minutos)

### 1. Pré-requisitos

- **Python 3.10+**: [Baixar Python](https://www.python.org/downloads/)
- **FFmpeg**: Obrigatório para processamento de áudio

**Instalar FFmpeg:**

```bash
# macOS (Homebrew)
brew install ffmpeg

# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg libavcodec-extra libsndfile1

# Windows
# Baixe de https://ffmpeg.org/download.html e adicione ao PATH
```

### 2. Clone o Repositório

```bash
git clone https://github.com/yourusername/djdownloader.git
cd djdownloader
```

### 3. Instalação Automática

**Linux/macOS:**

```bash
./install.sh
```

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure Credenciais do Spotify

```bash
# Ativa ambiente virtual (se não estiver ativo)
source venv/bin/activate  # Linux/macOS
# ou
.\venv\Scripts\activate   # Windows

# Wizard de configuração
python -m src.cli config setup
```

**Obter Credenciais:**

1. Acesse [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Faça login com sua conta Spotify
3. Clique em "Create App"
4. Preencha o formulário:
   - **App Name**: DJ Playlist Automator
   - **App Description**: Personal playlist downloader
   - **Redirect URI**: `http://localhost:8888/callback`
5. Após criar, copie:
   - **Client ID**
   - **Client Secret** (clique em "View client secret")
6. Cole no wizard de configuração

### 5. Teste a Configuração

```bash
python -m src.cli config test
```

Se ver "✅ Credenciais válidas!", está tudo pronto!

## Primeiro Uso

### Processar uma Playlist

```bash
python -m src.cli process "https://open.spotify.com/playlist/37i9dQZF1DXa2PvUpywmrr"
```

**Resultado:**

```
🎧 DJ PLAYLIST AUTOMATOR 🎧
═══════════════════════════

📋 Playlist: Deep House Vibes
📁 Destino: ./output
🎵 Formato: MP3
🔍 Análise: balanced

[Processando playlist... 100%]

📊 RESUMO DO PROCESSAMENTO
━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Sucesso:     48 tracks
❌ Falhas:      2 tracks
📊 Taxa:        96.0%
🎵 BPM Médio:   124
⏱️  Tempo:      623.4s

📁 Output: ./output
📦 ZIP: ./output/Deep_House_Vibes.zip (342.1 MB)

✅ Processamento concluído! 🎉
```

### Estrutura de Output

```
output/
├── Electronic/
│   ├── [128] - [8A] - Calvin Harris - Summer.mp3
│   ├── [130] - [5B] - Disclosure - Latch.mp3
│   └── ...
├── House/
│   └── [125] - [6A] - Artist - Track.mp3
├── playlist_info.txt
└── Deep_House_Vibes.zip
```

## Comandos Úteis

### Opções de Processamento

```bash
# Formato FLAC (lossless)
python -m src.cli process <URL> --format flac

# Diretório customizado
python -m src.cli process <URL> --output-dir ~/Music/DJ

# Sem criar ZIP
python -m src.cli process <URL> --no-zip

# Pular análise de áudio (mais rápido)
python -m src.cli process <URL> --skip-analysis

# Modo verbose (debug)
python -m src.cli process <URL> --verbose
```

### Comandos de Configuração

```bash
# Mostrar configuração atual
python -m src.cli config show

# Reconfigurar credenciais
python -m src.cli config setup

# Testar credenciais
python -m src.cli config test
```

### Ajuda

```bash
# Ajuda geral
python -m src.cli --help

# Ajuda de comando específico
python -m src.cli process --help
```

## Troubleshooting Rápido

### Erro: "FFmpeg not found"

**Solução:** Instale FFmpeg conforme instruções na seção de pré-requisitos.

### Erro: "Invalid Spotify credentials"

**Solução:**

1. Execute `python -m src.cli config setup`
2. Verifique se copiou Client ID e Secret corretamente
3. Certifique-se de não incluir espaços extras

### Baixa qualidade de áudio

**Causa:** YouTube nem sempre tem 320kbps.

**Solução:** O sistema tenta múltiplas fontes automaticamente. A qualidade real é mostrada no log.

### Track não encontrada

**Causa:** Música não disponível nas fontes de download.

**Solução:** Verifique `failed_tracks.txt` para lista de falhas. Essas tracks precisarão ser baixadas manualmente.

## Próximos Passos

### Importar no Software de DJ

**Rekordbox:**

1. Abra Rekordbox
2. File → Import → Import Folder
3. Selecione `./output`
4. BPM e Key já estarão corretos! ✅

**Serato:**

1. Abra Serato
2. Arraste pasta `./output` para crates
3. Metadados já incluídos! ✅

**Traktor:**

1. Abra Traktor
2. File → Import Music Folders
3. Selecione `./output`
4. Tags prontas para uso! ✅

### Mixagem Harmônica com Camelot

As tracks já estão marcadas com código Camelot para mixagem harmônica:

**Regras de Compatibilidade:**

- **Mesmo número, troca A↔B**: Transição perfeita (ex: 8A → 8B)
- **±1 número, mesma letra**: Transição energética (ex: 8B → 9B ou 7B)
- **Exemplo de set**: 8A → 8B → 9B → 9A → 10A...

### Personalizar Configuração

Edite `.env` para personalizar:

```bash
# Organizar por BPM ao invés de gênero
ORGANIZE_BY=bpm

# Usar análise mais precisa (mais lenta)
ANALYSIS_MODE=accurate
USE_ESSENTIA=true

# Mais downloads paralelos
MAX_PARALLEL_DOWNLOADS=10
```

## Dicas Pro

1. **Playlists grandes**: Processe em lotes de 50-100 tracks
2. **Qualidade**: Se precisar de máxima qualidade, use `--format flac`
3. **Velocidade**: Use `--skip-analysis` se já tem BPM/Key em outro software
4. **Organização**: Experimente diferentes `ORGANIZE_BY` no `.env`
5. **Backup**: Mantenha o arquivo ZIP como backup da playlist original

## Suporte

- **Issues**: [GitHub Issues](https://github.com/yourusername/djdownloader/issues)
- **Documentação Completa**: [README.md](README.md)

---

**Boas mixagens! 🎧🎉**
