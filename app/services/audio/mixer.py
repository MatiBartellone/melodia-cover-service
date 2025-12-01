"""
Audio Mixer Service for combining vocals and instrumentals.
"""

import logging
from pathlib import Path
from pydub import AudioSegment
import os

logger = logging.getLogger(__name__)

class AudioMixer:
    """
    Handles mixing of vocals and instrumental tracks.
    """
    
    def __init__(self):
        logger.info("AudioMixer initialized")
    
    def mix(
        self,
        vocals_path: str,
        instrumental_path: str,
        output_path: str,
        vocals_volume: float = 0.0,
        instrumental_volume: float = 0.0,
        output_format: str = "mp3",
        bitrate: str = "192k"
    ) -> str:
        """
        Mix vocals and instrumental tracks.
        
        Args:
            vocals_path: Path to vocals audio file
            instrumental_path: Path to instrumental audio file
            output_path: Path where mixed audio will be saved
            vocals_volume: Volume adjustment for vocals in dB (default: 0.0)
            instrumental_volume: Volume adjustment for instrumental in dB (default: 0.0)
            output_format: Output format ('mp3', 'wav', etc.)
            bitrate: Bitrate for MP3 export (default: '192k')
            
        Returns:
            str: Path to the mixed audio file
        """
        logger.info(f"Starting audio mixing")
        logger.info(f"  Vocals: {vocals_path}")
        logger.info(f"  Instrumental: {instrumental_path}")
        logger.info(f"  Output: {output_path}")
        logger.info(f"  Vocals volume: {vocals_volume} dB")
        logger.info(f"  Instrumental volume: {instrumental_volume} dB")
        
        try:
            # Verify files exist
            if not os.path.exists(vocals_path):
                raise FileNotFoundError(f"Vocals file not found: {vocals_path}")
            if not os.path.exists(instrumental_path):
                raise FileNotFoundError(f"Instrumental file not found: {instrumental_path}")
            
            # Create output directory if needed
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Load audio files
            logger.info("Loading vocals...")
            vocals = AudioSegment.from_file(vocals_path)
            
            logger.info("Loading instrumental...")
            instrumental = AudioSegment.from_file(instrumental_path)
            
            # Apply volume adjustments
            if vocals_volume != 0.0:
                logger.info(f"Adjusting vocals volume by {vocals_volume} dB")
                vocals = vocals + vocals_volume
            
            if instrumental_volume != 0.0:
                logger.info(f"Adjusting instrumental volume by {instrumental_volume} dB")
                instrumental = instrumental + instrumental_volume
            
            # Ensure both tracks have the same length (use the longer one)
            max_length = max(len(vocals), len(instrumental))
            
            if len(vocals) < max_length:
                logger.info(f"Padding vocals to match length ({max_length} ms)")
                silence = AudioSegment.silent(duration=max_length - len(vocals))
                vocals = vocals + silence
            
            if len(instrumental) < max_length:
                logger.info(f"Padding instrumental to match length ({max_length} ms)")
                silence = AudioSegment.silent(duration=max_length - len(instrumental))
                instrumental = instrumental + silence
            
            # Mix the tracks
            logger.info("Mixing tracks...")
            mixed = vocals.overlay(instrumental)
            
            # Export the mixed audio
            logger.info(f"Exporting to {output_format} format...")
            
            export_params = {
                "format": output_format,
            }
            
            if output_format == "mp3":
                export_params["bitrate"] = bitrate
            
            mixed.export(output_path, **export_params)
            
            # Verify output
            if not os.path.exists(output_path):
                raise RuntimeError(f"Failed to create output file: {output_path}")
            
            output_size_mb = os.path.getsize(output_path) / (1024 * 1024)
            duration_sec = len(mixed) / 1000.0
            
            logger.info(f"✓ Mixing complete!")
            logger.info(f"  Output: {output_path}")
            logger.info(f"  Size: {output_size_mb:.2f} MB")
            logger.info(f"  Duration: {duration_sec:.2f} seconds")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Audio mixing failed: {str(e)}")
            raise RuntimeError(f"Audio mixing failed: {str(e)}")
    
    def adjust_volume(
        self,
        audio_path: str,
        output_path: str,
        volume_change_db: float
    ) -> str:
        """
        Adjust volume of an audio file.
        
        Args:
            audio_path: Path to input audio
            output_path: Path for output audio
            volume_change_db: Volume change in dB (positive to increase, negative to decrease)
            
        Returns:
            str: Path to adjusted audio
        """
        logger.info(f"Adjusting volume by {volume_change_db} dB")
        
        try:
            audio = AudioSegment.from_file(audio_path)
            adjusted = audio + volume_change_db
            adjusted.export(output_path, format=Path(output_path).suffix[1:])
            
            logger.info(f"✓ Volume adjusted: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Volume adjustment failed: {str(e)}")
            raise RuntimeError(f"Volume adjustment failed: {str(e)}")


# Singleton instance
audio_mixer = AudioMixer()
