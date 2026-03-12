"""Analisador de áudio para detecção de BPM e Key."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import structlog

from audio.camelot import to_camelot, normalize_key_format
from utils.exceptions import AudioAnalysisError

logger = structlog.get_logger()


@dataclass
class AudioAnalysis:
    """Resultado de análise de áudio.
    
    Attributes:
        bpm: Batidas por minuto (float preciso)
        key: Key musical (ex: "C Major", "A Minor")
        camelot: Código Camelot (ex: "8B", "5A")
        confidence: Confiança da análise (0-1)
        energy: Energia da track (0-1)
        detected_genre: Gênero detectado (opcional)
    """

    bpm: float
    key: str
    camelot: str
    confidence: float = 0.8
    energy: float = 0.5
    detected_genre: Optional[str] = None

    @property
    def bpm_rounded(self) -> int:
        """BPM arredondado para inteiro."""
        return round(self.bpm)


class AudioAnalyzer:
    """Analisador de áudio usando librosa e opcionalmente essentia."""

    def __init__(self, use_essentia: bool = False, mode: str = "balanced"):
        """Inicializa analisador.
        
        Args:
            use_essentia: Se True, usa essentia para análise mais precisa
            mode: Modo de análise ('fast', 'balanced', 'accurate')
        """
        self.use_essentia = use_essentia
        self.mode = mode

        # Verifica disponibilidade de essentia
        if use_essentia:
            try:
                import essentia.standard

                self.essentia_available = True
                logger.info("audio_analyzer_initialized", backend="essentia", mode=mode)
            except ImportError:
                self.essentia_available = False
                logger.warning("essentia_not_available", fallback="librosa")
        else:
            self.essentia_available = False
            logger.info("audio_analyzer_initialized", backend="librosa", mode=mode)

    def analyze(self, audio_file: Path) -> AudioAnalysis:
        """Analisa arquivo de áudio completo (BPM + Key).
        
        Args:
            audio_file: Caminho para arquivo de áudio
            
        Returns:
            AudioAnalysis com resultados
            
        Raises:
            AudioAnalysisError: Se análise falhar
        """
        if not audio_file.exists():
            raise AudioAnalysisError(f"Arquivo não encontrado: {audio_file}")

        try:
            # Detecta BPM
            bpm = self.detect_bpm(audio_file)

            # Detecta Key
            key = self.detect_key(audio_file)

            # Converte para Camelot
            camelot = to_camelot(key)

            # Calcula energia (placeholder)
            energy = 0.7  # TODO: Implementar cálculo real

            logger.info(
                "audio_analysis_complete",
                file=audio_file.name,
                bpm=round(bpm),
                key=key,
                camelot=camelot,
            )

            return AudioAnalysis(
                bpm=bpm,
                key=key,
                camelot=camelot,
                confidence=0.85,
                energy=energy,
            )

        except Exception as e:
            logger.error("audio_analysis_failed", file=audio_file.name, error=str(e))
            raise AudioAnalysisError(f"Falha na análise: {e}")

    def detect_bpm(self, audio_file: Path) -> float:
        """Detecta BPM de um arquivo de áudio.
        
        Args:
            audio_file: Caminho para arquivo
            
        Returns:
            BPM detectado (float)
            
        Raises:
            AudioAnalysisError: Se detecção falhar
        """
        if self.essentia_available and self.use_essentia:
            return self._detect_bpm_essentia(audio_file)
        else:
            return self._detect_bpm_librosa(audio_file)

    def _detect_bpm_librosa(self, audio_file: Path) -> float:
        """Detecta BPM usando librosa.
        
        Args:
            audio_file: Caminho para arquivo
            
        Returns:
            BPM detectado
        """
        import librosa
        import numpy as np

        try:
            # Carrega áudio
            y, sr = librosa.load(str(audio_file), sr=None, duration=60)

            # Detecta beats e tempo
            tempo, beats = librosa.beat.beat_track(y=y, sr=sr)

            # Se retornou array, pega média
            if isinstance(tempo, np.ndarray):
                tempo = float(np.mean(tempo))
            else:
                tempo = float(tempo)

            # Validação e correção de BPM
            tempo = self._validate_and_correct_bpm(tempo)

            return tempo

        except Exception as e:
            raise AudioAnalysisError(f"Erro na detecção de BPM (librosa): {e}")

    def _detect_bpm_essentia(self, audio_file: Path) -> float:
        """Detecta BPM usando essentia (mais preciso).
        
        Args:
            audio_file: Caminho para arquivo
            
        Returns:
            BPM detectado
        """
        try:
            import essentia.standard as es

            # Carrega áudio
            loader = es.MonoLoader(filename=str(audio_file))
            audio = loader()

            # Detecta BPM
            rhythm_extractor = es.RhythmExtractor2013(method="multifeature")
            bpm, beats, _, _, _ = rhythm_extractor(audio)

            # Validação
            bpm = self._validate_and_correct_bpm(float(bpm))

            return bpm

        except Exception as e:
            raise AudioAnalysisError(f"Erro na detecção de BPM (essentia): {e}")

    def detect_key(self, audio_file: Path) -> str:
        """Detecta key musical de um arquivo.
        
        Args:
            audio_file: Caminho para arquivo
            
        Returns:
            Key musical (ex: "C Major", "A Minor")
            
        Raises:
            AudioAnalysisError: Se detecção falhar
        """
        if self.essentia_available and self.use_essentia:
            return self._detect_key_essentia(audio_file)
        else:
            return self._detect_key_librosa(audio_file)

    def _detect_key_librosa(self, audio_file: Path) -> str:
        """Detecta key usando librosa (chroma features).
        
        Args:
            audio_file: Caminho para arquivo
            
        Returns:
            Key musical
        """
        import librosa
        import numpy as np

        try:
            # Carrega áudio
            y, sr = librosa.load(str(audio_file), sr=None, duration=30)

            # Extrai chroma features
            chroma = librosa.feature.chroma_cqt(y=y, sr=sr)

            # Calcula média de cada nota
            chroma_mean = np.mean(chroma, axis=1)

            # Encontra nota dominante
            dominant_note_idx = np.argmax(chroma_mean)

            # Notas
            notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
            dominant_note = notes[dominant_note_idx]

            # Detecta modo (major vs minor) usando perfil harmônico
            # Simplificação: verifica se tem características de minor
            # (terceira menor mais proeminente)
            minor_third_idx = (dominant_note_idx + 3) % 12
            major_third_idx = (dominant_note_idx + 4) % 12

            is_minor = chroma_mean[minor_third_idx] > chroma_mean[major_third_idx]

            mode = "Minor" if is_minor else "Major"
            key = f"{dominant_note} {mode}"

            return key

        except Exception as e:
            logger.warning("key_detection_failed_librosa", error=str(e))
            return "C Major"  # Fallback

    def _detect_key_essentia(self, audio_file: Path) -> str:
        """Detecta key usando essentia (mais preciso).
        
        Args:
            audio_file: Caminho para arquivo
            
        Returns:
            Key musical
        """
        try:
            import essentia.standard as es

            # Carrega áudio
            loader = es.MonoLoader(filename=str(audio_file))
            audio = loader()

            # Extrator de key
            key_extractor = es.KeyExtractor()
            key, scale, strength = key_extractor(audio)

            # Normaliza formato
            mode = "Major" if scale == "major" else "Minor"
            key_normalized = f"{key.capitalize()} {mode}"

            return normalize_key_format(key_normalized)

        except Exception as e:
            logger.warning("key_detection_failed_essentia", error=str(e))
            return "C Major"  # Fallback

    def _validate_and_correct_bpm(self, bpm: float) -> float:
        """Valida e corrige BPM detectado.
        
        Alguns gêneros podem ter BPM detectado incorretamente
        (dobrado ou dividido). Esta função tenta corrigir.
        
        Args:
            bpm: BPM bruto detectado
            
        Returns:
            BPM corrigido
        """
        # Range típico: 60-200 BPM
        min_bpm = 60
        max_bpm = 200

        # Se BPM está muito baixo, dobra
        while bpm < min_bpm:
            bpm *= 2

        # Se BPM está muito alto, divide
        while bpm > max_bpm:
            bpm /= 2

        # Arredonda para 1 casa decimal
        return round(bpm, 1)
