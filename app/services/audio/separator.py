import subprocess
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class AudioSeparator:
    def __init__(self, model_name: str = "htdemucs", output_dir: str = "/tmp/covers"):
        self.model_name = model_name
        self.output_dir = output_dir

    def separate(self, input_path: str) -> tuple[str, str]:
        """
        Separates audio into vocals and instrumental using Demucs.
        
        Args:
            input_path: Path to the input audio file.
            
        Returns:
            Tuple[str, str]: Paths to (vocals.wav, instrumental.wav)
        """
        logger.info(f"Starting audio separation for {input_path} using model {self.model_name}")
        
        # Ensure output directory exists
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        
        # Construct command
        # demucs -n htdemucs --two-stems=vocals -o output_dir input_path
        # --two-stems=vocals forces generation of 'vocals.wav' and 'no_vocals.wav' (instrumental)
        cmd = [
            "demucs",
            "-n", self.model_name,
            "--two-stems", "vocals",
            "-o", self.output_dir,
            input_path
        ]
        
        try:
            # Run Demucs with explicit UTF-8 encoding
            # This prevents ASCII decode errors when the audio filename or Demucs output contains special characters
            subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
        except subprocess.CalledProcessError as e:
            logger.error(f"Demucs failed: {e.stderr}")
            raise RuntimeError(f"Audio separation failed: {e.stderr}")

        # Determine output paths
        # Demucs creates a folder structure: output_dir/model_name/song_name/
        song_name = Path(input_path).stem
        base_path = Path(self.output_dir) / self.model_name / song_name
        
        vocals_path = base_path / "vocals.wav"
        instrumental_path = base_path / "no_vocals.wav"
        
        if not vocals_path.exists():
            raise FileNotFoundError(f"Vocals file not found at {vocals_path}")
        if not instrumental_path.exists():
            raise FileNotFoundError(f"Instrumental file not found at {instrumental_path}")
            
        logger.info(f"Separation complete. Vocals: {vocals_path}, Instrumental: {instrumental_path}")
        return str(vocals_path), str(instrumental_path)
