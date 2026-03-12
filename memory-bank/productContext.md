# Product Context: DJ Playlist Automator

## Por Que Este Projeto Existe

### O Problema Real
DJs profissionais e amadores enfrentam um workflow manual e tedioso:
1. **Descoberta**: Encontrar músicas no Spotify/YouTube
2. **Download Manual**: Baixar uma por uma de várias fontes
3. **Análise Técnica**: Abrir cada arquivo em software de DJ para detectar BPM/Key
4. **Organização**: Criar estrutura de pastas, renomear arquivos manualmente
5. **Tagging**: Editar metadados ID3 individualmente

Este processo pode levar **3-5 horas** para uma playlist de 50 músicas.

### Nossa Solução
Automatizar 100% deste workflow em **um único comando CLI**:
```bash
djdownloader process "https://open.spotify.com/playlist/xyz"
```

Resultado: Pasta organizada por gênero, arquivos renomeados com BPM/Key, tags profissionais, pronta para importar no Rekordbox/Serato.

## Como Funciona (User Journey)

### Fluxo Primário
```mermaid
flowchart TD
    Start[Usuário cola URL do Spotify] --> Validate{URL Válida?}
    Validate -->|Não| Error[Mensagem de Erro]
    Validate -->|Sim| Extract[Extrair Metadados]
    Extract --> Preview[Mostrar Lista: 50 tracks encontradas]
    Preview --> Confirm{Usuário confirma?}
    Confirm -->|Não| Cancel[Cancelar]
    Confirm -->|Sim| Download[Download em Paralelo]
    Download --> Analyze[Análise BPM/Key]
    Analyze --> Tag[Injetar Metadados]
    Tag --> Organize[Organizar por Gênero]
    Organize --> Zip[Criar ZIP]
    Zip --> Complete[✓ Concluído: /output/playlist.zip]
```

### Interação Detalhada

#### 1. Input
```bash
$ djdownloader process "https://open.spotify.com/playlist/37i9dQZF1DXa2PvUpywmrr" --format mp3
```

#### 2. Validação e Preview
```
🎧 DJ Playlist Automator v1.0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ Playlist encontrada: "Deep House Vibes"
✓ Total de tracks: 48
✓ Formato: MP3 (320kbps)
✓ Destino: ./output/

Tracks Preview:
  1. Calvin Harris - Summer (4:33)
  2. Disclosure - Latch ft. Sam Smith (4:15)
  ...

Continuar? [y/N]:
```

#### 3. Processamento
```
Fase 1/5: Download de Áudio
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% | 48/48 tracks | 5 min

Fase 2/5: Análise de BPM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% | 48/48 tracks | 3 min

Fase 3/5: Detecção de Key
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% | 48/48 tracks | 2 min

Fase 4/5: Tagging e Renomeação
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% | 48/48 tracks | 1 min

Fase 5/5: Empacotamento
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% | Criando ZIP...
```

#### 4. Resultado
```
✅ Processamento Concluído!

Estatísticas:
  • Sucesso: 46/48 tracks (95.8%)
  • Falhas: 2 tracks (ver failed_tracks.txt)
  • BPM médio: 124 BPM
  • Tempo total: 11min 23s
  • Tamanho: 342 MB

Estrutura:
  output/
  ├── Electronic/
  │   ├── [128] - 8A - Calvin Harris - Summer.mp3
  │   ├── [122] - 5B - Disclosure - Latch.mp3
  │   └── ...
  ├── House/
  │   └── ...
  └── Deep_House_Vibes.zip (342 MB)

Pronto para importar! 🎉
```

## Experiência de Usuário

### Princípios UX
1. **Transparência**: Usuário vê exatamente o que está acontecendo em cada fase
2. **Controle**: Pode cancelar a qualquer momento (Ctrl+C)
3. **Feedback**: Progress bars e logs claros
4. **Confiabilidade**: Logs de erros detalhados, nunca perde o progresso
5. **Eficiência**: Defaults inteligentes, mínima configuração necessária

### Comandos Principais

#### Comando Process (Principal)
```bash
djdownloader process <URL> [opções]
```

**Opções**:
- `--format [mp3|flac|both]`: Formato de saída (default: mp3)
- `--output-dir <path>`: Diretório destino (default: ./output)
- `--no-zip`: Não criar arquivo ZIP
- `--skip-analysis`: Pular análise de áudio (mais rápido, menos preciso)
- `--verbose`: Modo detalhado com logs completos
- `--config <path>`: Usar arquivo de configuração customizado

#### Comando Config
```bash
djdownloader config setup    # Wizard de configuração
djdownloader config test     # Testar credenciais Spotify
djdownloader config show     # Mostrar configuração atual
```

### Casos de Uso

#### Caso 1: DJ preparando set para evento
**Contexto**: DJ tem 3 horas para preparar playlist de 60 músicas para um evento de house music.

**Workflow**:
1. Cria playlist no Spotify com tracks desejadas
2. Roda `djdownloader process <URL> --format mp3`
3. Aguarda 15 minutos enquanto faz outras preparações
4. Importa pasta no Rekordbox
5. Todos os BPMs e Keys já estão corretos, pronto para mixar

**Valor**: Economiza 2-3 horas de trabalho manual.

#### Caso 2: Produtor organizando biblioteca
**Contexto**: Produtor tem 500 músicas desorganizadas, quer catalogar por BPM e Key.

**Workflow**:
1. Cria playlists menores no Spotify (100 tracks cada)
2. Processa cada playlist: `djdownloader process <URL> --format flac`
3. Sistema organiza automaticamente por gênero e adiciona BPM/Key nos nomes
4. Importa no DAW com metadados corretos

**Valor**: Biblioteca organizada em dias ao invés de semanas.

#### Caso 3: Curador testando compatibilidade harmônica
**Contexto**: Curador quer criar playlist com transições harmônicas perfeitas.

**Workflow**:
1. Baixa playlist base com `djdownloader`
2. Verifica Keys no sistema Camelot (já convertidos)
3. Reordena tracks para mixagem harmônica (ex: 8A → 9A → 9B)

**Valor**: Sistema Camelot automatizado facilita mixagem harmônica.

## Problemas que Resolvemos

### 1. Qualidade de Áudio Inconsistente
**Problema**: Baixar do YouTube resulta em qualidade variável (128kbps a 256kbps).
**Solução**: Sistema de fallback busca melhor fonte disponível, valida bitrate.

### 2. Análise de BPM Imprecisa
**Problema**: BPM detectado manualmente ou por software simples pode estar errado (ex: 128 vs 64 BPM).
**Solução**: Librosa com validação inteligente (range 60-200 BPM, correção de multiplicadores).

### 3. Sistema de Keys Confuso
**Problema**: Keys musicais (C# Minor, Eb Major) são difíceis de usar para mixagem rápida.
**Solução**: Conversão automática para Camelot Wheel (1A-12B), sistema padrão de DJs.

### 4. Organização Manual Demorada
**Problema**: Renomear 100 arquivos manualmente com BPM e Key leva horas.
**Solução**: Nomenclatura automática padronizada: `[128] - 8A - Artist - Track.mp3`.

### 5. Tags ID3 Incompletas
**Problema**: Arquivos baixados não têm capas de álbum, BPM ou outros metadados.
**Solução**: Extração de todos os metadados do Spotify + análise DSP injetados nas tags.

## Objetivos de Experiência

### Performance
- **Rapidez**: < 20s por track (download + análise)
- **Paralelização**: 5 downloads simultâneos
- **Responsividade**: Progress bars em tempo real

### Confiabilidade
- **Taxa de Sucesso**: > 95% de tracks baixadas com sucesso
- **Fallback**: Tentar múltiplas fontes antes de desistir
- **Logs**: Arquivo detalhado de tracks que falharam

### Clareza
- **Feedback Visual**: Cores, emojis, progress bars
- **Mensagens de Erro**: Claras e acionáveis
- **Documentação**: README completo com exemplos

## Limitações Conhecidas

1. **Qualidade de Áudio**: Dependente das fontes (YouTube é lossy)
2. **Precisão de Key**: Detecção por software não é 100% precisa (85-90%)
3. **Playlists Muito Longas**: > 100 tracks pode ser lento (limitar ou processar em lotes)
4. **Legalidade**: Zona cinzenta de copyright (avisar usuários)
5. **Rate Limiting**: API Spotify e fontes de download têm limites

## Futuro: Expansão Web

Na versão futura (v2.0), planejamos interface web:
- Upload de playlists via interface gráfica
- Processamento em background com Celery
- Download via browser do arquivo ZIP
- Preview de análises antes do download
- Dashboard com histórico de playlists processadas
