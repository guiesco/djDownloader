"""Mensagens de erro amigáveis para o usuário."""


def format_download_error(raw_error: str) -> str:
    """Traduz erros técnicos de download em mensagens claras para o usuário.

    Args:
        raw_error: Mensagem de erro original (exceção ou string).

    Returns:
        Mensagem formatada e legível.
    """
    if not raw_error or not raw_error.strip():
        return "Falha desconhecida no download."

    err = raw_error.strip()

    # Arquivo não encontrado após download (yt-dlp move interno, etc.)
    if "No such file or directory" in err or "No such file" in err:
        if "temp_downloads" in err or "webm" in err.lower() or "mp3" in err.lower():
            return (
                "Não foi possível obter o áudio: vídeo não encontrado no YouTube "
                "ou falha na conversão para áudio."
            )
        return "Arquivo de áudio não foi gerado pelo downloader."

    # Nenhum resultado na busca
    if "Nenhum resultado" in err or "no results" in err.lower() or "not found" in err.lower():
        return "Nenhum resultado encontrado no YouTube para esta faixa."

    # Downloader não disponível
    if "não está instalado" in err or "not installed" in err.lower():
        return err  # já em português ou claro

    if "Nenhum downloader disponível" in err:
        return "Nenhum downloader disponível (instale yt-dlp: pip install yt-dlp)."

    if "Todos os downloaders falharam" in err:
        return "Nenhum downloader (SpotDL ou yt-dlp) conseguiu baixar esta faixa."

    # SpotDL / Spotify client
    if "spotify client has already been initialized" in err.lower():
        return "SpotDL indisponível para esta faixa; o fallback (yt-dlp) foi usado mas também falhou."

    if "SPOTIFY_CLIENT_ID" in err and "obrigatório" in err:
        return "Credenciais do Spotify necessárias para SpotDL; use yt-dlp ou configure .env."

    # Rede / permissão
    if "Operation not permitted" in err or "Permission denied" in err:
        return "Permissão negada ao acessar pasta temporária do downloader."

    if "timeout" in err.lower() or "timed out" in err.lower():
        return "Tempo esgotado ao tentar baixar; tente novamente mais tarde."

    if "network" in err.lower() or "connection" in err.lower():
        return "Erro de rede ao baixar; verifique sua conexão."

    # Exceção genérica do manager
    if err.startswith("Exceção durante download:"):
        inner = err.replace("Exceção durante download:", "").strip()
        return f"Erro no download: {format_download_error(inner)}"

    # Manter mensagens já claras em português
    if any(
        x in err
        for x in [
            "não encontrado",
            "não foi possível",
            "falha",
            "erro",
            "indisponível",
            "inválido",
        ]
    ):
        return err

    # Para erros técnicos longos, resumir
    if len(err) > 200:
        return f"Falha no download: {err[:150].strip()}..."

    return f"Falha no download: {err}"
