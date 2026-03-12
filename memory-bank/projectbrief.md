# Project Brief: DJ Playlist Automator

## Visão Geral
Sistema CLI em Python para automatizar o download, análise técnica e organização de playlists do Spotify para uso profissional em softwares de DJ (Rekordbox, Serato, Traktor).

## Problema
DJs gastam horas pesquisando músicas, baixando manualmente, analisando BPM/Key e organizando bibliotecas. Este processo manual é ineficiente e propenso a erros.

## Solução
Ferramenta automatizada que:
1. Lê playlists do Spotify via URL
2. Baixa áudio em alta qualidade (320kbps MP3 ou FLAC)
3. Analisa BPM e Tom Musical (Key) usando DSP
4. Converte keys para sistema Camelot Wheel
5. Injeta metadados profissionais (tags ID3)
6. Organiza por gênero musical
7. Gera pacote ZIP pronto para uso

## Objetivos do Produto
- **Velocidade**: Processar playlists de 100 músicas em < 30 minutos
- **Qualidade**: Áudio mínimo de 320kbps, análise precisa de BPM/Key
- **Usabilidade**: Interface CLI simples e intuitiva
- **Confiabilidade**: Sistema de fallback para downloads, retry logic

## Requisitos Críticos

### Funcionais
- RF-01: Integração com API Spotify para metadados
- RF-02: Download multi-source com fallback (spotdl → yt-dlp)
- RF-03: Análise de BPM via librosa
- RF-04: Detecção de Key e conversão Camelot
- RF-05: Tagging ID3v2.4 / Vorbis Comments
- RF-06: Organização por gênero musical
- RF-07: Nomenclatura padronizada: `[BPM] - [KEY] - Artista - Nome.ext`

### Não Funcionais
- RNF-01: Processamento paralelo (até 5 downloads simultâneos)
- RNF-02: Suporte a playlists de até 100 tracks
- RNF-03: Tratamento robusto de erros com logging
- RNF-04: Interface CLI profissional com progress bars

## Usuário-Alvo
- DJs amadores e profissionais
- Produtores musicais
- Curadores de playlists
- Técnicos de áudio

## Escopo Inicial (MVP)
1. CLI funcional com comando `process`
2. Integração Spotify (playlists públicas)
3. Download via spotdl + yt-dlp
4. Análise básica de BPM/Key (librosa)
5. Tagging MP3 e FLAC
6. Organização por gênero
7. Exportação ZIP

## Fora do Escopo (v1.0)
- Interface Web
- Integração com Beatport/SoundCloud
- Export para formatos proprietários (.nml, .xml)
- Detecção de gênero via ML
- Playlists privadas/autenticação de usuário

## Tecnologias Core
- **Python 3.10+**
- **spotipy**: API Spotify
- **yt-dlp + spotdl**: Download de áudio
- **librosa**: Análise DSP
- **mutagen**: Tagging
- **click**: Framework CLI

## Métricas de Sucesso
1. Taxa de sucesso de download > 95%
2. Precisão de BPM ± 2 BPM
3. Precisão de Key > 85%
4. Tempo de processamento < 20s por track
5. Zero crashes em playlists típicas (< 50 tracks)

## Restrições e Avisos Legais
⚠️ **Uso Educacional/Pessoal**: Este projeto é para fins educacionais. Download de conteúdo protegido pode violar termos de serviço e leis de copyright. Usuários são responsáveis pelo uso da ferramenta.

## Roadmap Futuro
- **v1.1**: Interface Web com Flask
- **v1.2**: Integração Beatport/SoundCloud
- **v2.0**: Export para formatos de DJ software
- **v2.1**: Detecção de gênero via ML
- **v3.0**: Recomendações de mixagem baseadas em compatibilidade harmônica
