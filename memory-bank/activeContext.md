# Active Context: DJ Playlist Automator

## Current Phase: Implementação Inicial (Fase 1-8)

**Data**: 2026-03-12
**Status**: Em desenvolvimento ativo

## Foco Atual

### O Que Estamos Fazendo Agora
Implementando o sistema completo do DJ Playlist Automator do zero, seguindo a arquitetura modular planejada.

**Fase Atual**: Fase 1 - Fundação e Memory Bank
- ✅ Memory Bank criado (projectbrief, productContext, systemPatterns, techContext)
- 🔄 Estrutura de diretórios em criação
- ⏳ Arquivos de configuração pendentes

## Decisões Técnicas Recentes

### 1. Escolha de Múltiplas Fontes de Download
**Decisão**: Implementar sistema de fallback com spotdl e yt-dlp
**Razão**: Maximizar taxa de sucesso de downloads, já que nenhuma fonte é 100% confiável
**Impacto**: Arquitetura de downloaders mais complexa, mas mais robusta

### 2. Organização por Gênero
**Decisão**: Usar gênero do Spotify como critério de organização principal
**Razão**: Preferência específica do usuário, facilita navegação para DJs
**Impacto**: Necessário extrair e processar gêneros na fase do Spotify

### 3. Suporte a MP3 e FLAC
**Decisão**: Implementar ambos os formatos com escolha do usuário
**Razão**: DJs têm preferências diferentes (compatibilidade vs qualidade)
**Impacto**: Tagging precisa suportar ID3v2.4 e Vorbis Comments

### 4. Análise Balanceada
**Decisão**: Usar librosa por padrão, essentia como opcional
**Razão**: Balance entre precisão e velocidade, librosa é mais fácil de instalar
**Impacto**: Código deve suportar ambos com fallback gracioso

### 5. CLI com Click + Rich
**Decisão**: Click para framework, Rich para UI
**Razão**: Click é robusto e maduro, Rich oferece UI moderna sem complexidade de TUI
**Impacto**: Experiência visual superior, código mais legível

## Próximas Ações Imediatas

### Em Andamento
1. Completar estrutura de diretórios (`src/`, `tests/`, etc)
2. Criar arquivos de configuração (`.env.example`, `requirements.txt`, `setup.py`)
3. Implementar módulos core na ordem de dependência

### Próximos Passos (Sequencial)
1. **Spotify Module** (Fase 2)
   - Implementar `SpotifyClient` com autenticação
   - Extração de metadados de playlists
   - Criar guia de credenciais no README
   
2. **Download System** (Fase 3)
   - Interface `BaseDownloader`
   - Implementação spotdl e yt-dlp
   - Manager com fallback chain
   
3. **Audio Analyzer** (Fase 4)
   - Detecção de BPM com librosa
   - Detecção de Key com chroma features
   - Conversão para Camelot Wheel

4. **Metadata Tagger** (Fase 5)
   - Suporte ID3v2.4 (MP3)
   - Suporte Vorbis Comments (FLAC)
   - Embedding de capas

5. **File Organizer** (Fase 6)
   - Organização por gênero
   - Renomeação com padrão BPM-Key
   - Sanitização de nomes

6. **CLI Interface** (Fase 7)
   - Comando `process` principal
   - Comando `config` para setup
   - Progress bars e UI rica

7. **Packaging** (Fase 8)
   - Compressão ZIP
   - Metadata summary
   - Cleanup de temporários

## Questões em Aberto

### Técnicas
1. **Cache de Análises**: Devemos cachear resultados de BPM/Key para evitar reprocessamento?
   - **Proposta**: Usar hash SHA256 do arquivo como key, armazenar em JSON local
   - **Benefício**: Reprocessar playlist economiza tempo
   - **Decisão**: Implementar na v1.1, não é crítico para MVP

2. **Essentia Installation**: Como lidar com instalação opcional do essentia?
   - **Proposta**: Documentar no README como opcional, código deve funcionar sem
   - **Fallback**: Usar apenas librosa se essentia não disponível
   - **Decisão**: Implementado via try/except no AudioAnalyzer

3. **API Rate Limiting**: Implementar rate limiting proativo ou reativo?
   - **Proposta**: Reativo com retry + backoff exponencial (tenacity)
   - **Razão**: Spotify API não tem limite oficial documentado
   - **Decisão**: Implementar com tenacity decorator

### Experiência de Usuário
1. **Confirmação de Download**: Sempre pedir confirmação ou ter flag --yes?
   - **Proposta**: Pedir por padrão, --yes para CI/automation
   - **Decisão**: Implementar ambos

2. **Preview de Tracks**: Mostrar todas ou apenas primeiras 10?
   - **Proposta**: Mostrar 10, indicar "... e mais X tracks"
   - **Decisão**: Implementar preview truncado

3. **Log de Falhas**: Criar arquivo separado ou incluir no log geral?
   - **Proposta**: Arquivo separado `failed_tracks.txt` para fácil referência
   - **Decisão**: Ambos - log geral + arquivo separado

## Padrões de Código Estabelecidos

### Naming Conventions
- **Classes**: PascalCase (`SpotifyClient`, `AudioAnalyzer`)
- **Functions**: snake_case (`download_track`, `analyze_bpm`)
- **Constants**: UPPER_SNAKE_CASE (`CAMELOT_WHEEL`, `MAX_WORKERS`)
- **Private**: underscore prefix (`_internal_method`)

### Type Hints
Usar type hints em todas as funções:
```python
def download_track(track_info: TrackInfo, output_dir: Path) -> DownloadResult:
    ...
```

### Error Handling
Usar custom exceptions para fluxo de controle:
```python
class SpotifyAPIError(Exception): ...
class DownloadFailedError(Exception): ...
class AudioAnalysisError(Exception): ...
```

### Logging
Usar structlog para logging estruturado:
```python
logger.info("track_processed", 
            track_id=track.id,
            bpm=result.bpm,
            key=result.camelot)
```

### Docstrings
Google style docstrings:
```python
def analyze_bpm(audio_file: Path) -> float:
    """Analisa BPM de um arquivo de áudio.
    
    Args:
        audio_file: Caminho para arquivo de áudio
        
    Returns:
        BPM detectado (arredondado)
        
    Raises:
        AudioAnalysisError: Se análise falhar
    """
    ...
```

## Riscos e Mitigações

### Risco 1: Qualidade de Download Inconsistente
**Impacto**: Alto - Usuários esperam 320kbps
**Probabilidade**: Média - YouTube nem sempre tem qualidade máxima
**Mitigação**: 
- Validação de bitrate pós-download
- Fallback para múltiplas fontes
- Avisar usuário sobre qualidade real obtida

### Risco 2: Detecção de BPM Imprecisa
**Impacto**: Alto - BPM errado inutiliza a ferramenta para DJs
**Probabilidade**: Média - Alguns gêneros são difíceis (dubstep, DnB)
**Mitigação**:
- Validação de range (60-200 BPM)
- Correção de multiplicadores (128 vs 64)
- Permitir análise manual posterior

### Risco 3: Rate Limiting de APIs
**Impacto**: Médio - Pode travar processamento
**Probabilidade**: Baixa - Spotify API é generosa
**Mitigação**:
- Retry com backoff exponencial
- Cache de metadados do Spotify
- Throttling configurável

### Risco 4: Legalidade do Download
**Impacto**: Alto - Questões legais podem afetar distribuição
**Probabilidade**: Alta - Download de conteúdo protegido é zona cinzenta
**Mitigação**:
- Aviso legal claro no README
- Disclaimer no CLI na primeira execução
- Documentar como uso educacional/pessoal

## Métricas de Progresso

### Implementação
- [x] Memory Bank completo
- [ ] Estrutura de diretórios (0%)
- [ ] Arquivos de configuração (0%)
- [ ] Módulo Spotify (0%)
- [ ] Sistema de Download (0%)
- [ ] Audio Analyzer (0%)
- [ ] Metadata Tagger (0%)
- [ ] File Organizer (0%)
- [ ] CLI Interface (0%)
- [ ] Packaging System (0%)

### Testes
- [ ] Unit tests (0%)
- [ ] Integration tests (0%)
- [ ] Manual testing (0%)

### Documentação
- [x] Memory Bank (100%)
- [ ] README.md (0%)
- [ ] API Documentation (0%)
- [ ] User Guide (0%)

## Notas de Desenvolvimento

### Comandos Úteis Durante Dev
```bash
# Rodar testes
pytest tests/

# Type checking
mypy src/

# Linting
ruff check src/
black src/

# Rodar CLI local
python -m src.cli process <url>
```

### Estrutura de Commits
Seguir conventional commits:
- `feat: adiciona módulo Spotify`
- `fix: corrige detecção de BPM em dubstep`
- `docs: atualiza README com guia de instalação`
- `refactor: reorganiza estrutura de downloaders`
- `test: adiciona testes para Camelot conversion`

## Referências Rápidas

### APIs e Documentação
- [Spotify Web API](https://developer.spotify.com/documentation/web-api)
- [yt-dlp Documentation](https://github.com/yt-dlp/yt-dlp)
- [librosa Documentation](https://librosa.org/doc/latest/)
- [mutagen Documentation](https://mutagen.readthedocs.io/)
- [Click Documentation](https://click.palletsprojects.com/)

### Camelot Wheel Reference
![Camelot Wheel](https://en.wikipedia.org/wiki/Harmonic_mixing#/media/File:Camelot_wheel.png)
- Mover ±1 número: Transição energética
- Mover entre A/B com mesmo número: Transição relativa (perfeita)
- Exemplo: 8A (Am) → 8B (C) → 9B (G) = mixagem harmônica perfeita

## Estado do Projeto
**Last Updated**: 2026-03-12
**Current Sprint**: Setup & Foundation
**Next Milestone**: Módulo Spotify funcional
**Estimated Completion**: Todas as fases completas até final do dia
