import re
import unicodedata

import numpy as np
from loguru import logger
from faster_whisper import WhisperModel

from .asr_interface import ASRInterface


class VoiceRecognition(ASRInterface):
    BEAM_SEARCH = False
    MIN_AUDIO_SECONDS = 0.25
    MIN_RMS = 0.0025
    MAX_NO_SPEECH_PROB = 0.8
    # SAMPLE_RATE # Defined in asr_interface.py

    def __init__(
        self,
        model_path: str = "small",
        download_root: str = None,
        language: str = "pt",
        device: str = "auto",
        compute_type: str = "int8",
        prompt: str = None,
    ) -> None:
        self.MODEL_PATH = model_path
        self.LANG = self._normalize_language(language)
        self.prompt = prompt
        self.model = WhisperModel(
            model_size_or_path=model_path,
            download_root=download_root,
            device=device,
            compute_type=compute_type,
        )

    def transcribe_np(self, audio: np.ndarray) -> str:
        if audio is None or audio.size == 0:
            return ""
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)

        duration = float(audio.shape[0]) / float(self.SAMPLE_RATE)
        if duration < self.MIN_AUDIO_SECONDS:
            logger.debug(
                f"Skipping transcription: audio too short ({duration:.3f}s < {self.MIN_AUDIO_SECONDS:.3f}s)."
            )
            return ""

        rms = float(np.sqrt(np.mean(np.square(audio))))
        if not np.isfinite(rms) or rms < self.MIN_RMS:
            logger.debug(
                f"Skipping transcription: low audio energy (rms={rms:.6f}, threshold={self.MIN_RMS:.6f})."
            )
            return ""

        try:
            transcribe_kwargs = {
                "beam_size": 5 if self.BEAM_SEARCH else 1,
                "language": self.LANG if self.LANG else None,
                "condition_on_previous_text": False,
                "vad_filter": True,
                "temperature": 0.0,
            }
            if self.prompt:
                transcribe_kwargs["initial_prompt"] = self.prompt

            segments, _ = self.model.transcribe(audio, **transcribe_kwargs)

            accepted_segments: list[str] = []
            for segment in segments:
                segment_text = segment.text.strip()
                if not segment_text:
                    continue
                no_speech_prob = float(getattr(segment, "no_speech_prob", 0.0))
                if no_speech_prob > self.MAX_NO_SPEECH_PROB:
                    continue
                accepted_segments.append(segment_text)

            if not accepted_segments:
                return ""

            text = " ".join(accepted_segments).strip()
            if self._is_garbage_text(text):
                logger.warning(
                    f"Discarding suspicious transcription for language '{self.LANG}': {text!r}"
                )
                return ""

            return text
        except Exception as e:
            logger.warning(f"faster-whisper transcription failed: {e}")
            return ""

    def _normalize_language(self, language: str | None) -> str | None:
        if language is None:
            return None
        normalized = str(language).strip().lower()
        if not normalized or normalized == "auto":
            return None
        if normalized in {"pt-br", "pt_br", "ptbr"}:
            return "pt"
        return normalized

    def _is_garbage_text(self, text: str) -> bool:
        cleaned = text.strip()
        if not cleaned:
            return True

        if not any(ch.isalnum() for ch in cleaned):
            return True

        # Reject non-latin script outputs when Portuguese is explicitly requested.
        if self.LANG == "pt":
            non_latin_letters = 0
            letters = 0
            for ch in cleaned:
                if not ch.isalpha():
                    continue
                letters += 1
                if "LATIN" not in unicodedata.name(ch, ""):
                    non_latin_letters += 1

            if letters > 0 and (non_latin_letters / letters) > 0.35:
                return True

            cjk_or_kana = re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", cleaned)
            if len(cleaned) > 0 and (len(cjk_or_kana) / len(cleaned)) > 0.20:
                return True

        return False
