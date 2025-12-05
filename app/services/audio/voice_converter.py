"""
Voice Converter Service using RVC (Retrieval-based Voice Conversion).
This service handles the transformation of vocals using trained voice models.
"""

import logging
import os
from pathlib import Path
import torch
from rvc_python.infer import RVCInference
logger = logging.getLogger(__name__)

class VoiceConverter:
    """
    Handles voice conversion using RVC models via rvc-python.
    Transforms input vocals to match the target voice model.
    """
    
    def __init__(self, device=None):
        """
        Initialize the voice converter.
        
        Args:
            device: Device to use for inference ('cuda', 'cpu', or None for auto-detect)
        """
        # Lazy imports to avoid loading torch in test environments

        
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"VoiceConverter initialized with device: {self.device}")
        
        # Initialize RVC Inference engine
        self.rvc = RVCInference(device=self.device)
        
    def convert(
        self,
        input_audio_path: str,
        model_path: str,
        index_path: str | None,
        output_path: str,
        pitch_shift: int = 0,
        index_rate: float = 0.75,
        filter_radius: int = 3,
        rms_mix_rate: float = 0.25,
        protect: float = 0.33,
        rvc_version: str = "v2"
    ) -> str:
        """
        Convert vocals using RVC model.
        
        Args:
            input_audio_path: Path to input vocals audio file
            model_path: Path to the RVC model (.pth file)
            index_path: Path to the index file (.index file)
            output_path: Path where the converted audio will be saved
            pitch_shift: Pitch shift in semitones (default: 0)
            index_rate: How much to use the index for retrieval (0-1, default: 0.75)
            filter_radius: Median filtering radius for pitch (default: 3)
            rms_mix_rate: Volume envelope mix rate (default: 0.25)
            protect: Protection for voiceless consonants (0-0.5, default: 0.33)
            rvc_version: RVC model version ('v1' or 'v2', default: 'v2')
            
        Returns:
            str: Path to the converted audio file
        """
        logger.info(f"Starting RVC conversion")
        logger.info(f"  Input: {input_audio_path}")
        logger.info(f"  Model: {model_path}")
        logger.info(f"  Index: {index_path}")
        logger.info(f"  Output: {output_path}")
        logger.info(f"  Pitch shift: {pitch_shift}")
        logger.info(f"  RVC Version: {rvc_version}")
        
        try:
            # Verify files exist
            if not os.path.exists(input_audio_path):
                raise FileNotFoundError(f"Input audio not found: {input_audio_path}")
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Model not found: {model_path}")
            # Index is optional in some RVC implementations but we enforce it for quality
            if index_path and not os.path.exists(index_path):
                logger.warning(f"Index not found: {index_path}. Proceeding without index.")
                index_path = None
            
            # Create output directory if it doesn't exist
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # DEBUG: Inspect signature and attributes (AGAIN)
            import inspect
            logger.info(f"DEBUG: load_model signature: {inspect.signature(self.rvc.load_model)}")
            logger.info(f"DEBUG: RVC attributes: {dir(self.rvc)}")

            # Load the model (Copy to Default Dir Strategy)
            # RVC expects: models_dir/model_name/model.pth
            # We must create a directory for the model!
            
            model_name_stem = Path(model_path).stem
            parent_name = Path(model_path).parent.name
            unique_model_name = f"{parent_name}_{model_name_stem}" # This will be the directory name and model name
            
            # 1. Identify where RVC expects models
            default_models_dir = getattr(self.rvc, 'models_dir', None)
            if not default_models_dir:
                default_models_dir = os.getcwd()
            
            logger.info(f"RVC default models_dir is: {default_models_dir}")
            
            # 2. Create specific model directory
            model_specific_dir = os.path.join(default_models_dir, unique_model_name)
            os.makedirs(model_specific_dir, exist_ok=True)
            
            # 3. Copy model to that directory
            # The file inside can be named anything ending in .pth, but let's keep it consistent
            target_filename = f"{unique_model_name}{Path(model_path).suffix}"
            target_path = os.path.join(model_specific_dir, target_filename)
            
            if os.path.abspath(model_path) != os.path.abspath(target_path):
                if not os.path.exists(target_path):
                    logger.info(f"Copying model to specific dir: {target_path}")
                    import shutil
                    shutil.copy(model_path, target_path)
                else:
                    logger.info(f"Model already exists in specific dir: {target_path}")
            
            # 4. Load model by name with correct version
            logger.info(f"Loading model by name: {unique_model_name} (version: {rvc_version})")
            
            # Refresh available models if the new model is not known
            if hasattr(self.rvc, 'models'):
                if unique_model_name not in self.rvc.models:
                    logger.info(f"Model {unique_model_name} not in internal list. Refreshing models...")
                    if hasattr(self.rvc, '_load_available_models'):
                        self.rvc.models = self.rvc._load_available_models()
                    else:
                        logger.info("Re-initializing RVC instance to detect new models")
                        self.rvc = RVCInference(device=self.device)

            # Load model with version parameter
            try:
                self.rvc.load_model(unique_model_name, version=rvc_version)
            except TypeError:
                # Fallback for older versions that don't support version parameter
                self.rvc.load_model(unique_model_name)

            # Manual Index Setting
            if index_path:
                logger.info(f"Setting index file: {index_path}")
                if hasattr(self.rvc, 'index_file'):
                     self.rvc.index_file = index_path
                elif hasattr(self.rvc, 'index_path'):
                     self.rvc.index_path = index_path
            
            # Set inference parameters
            logger.info("Setting inference parameters...")
            self.rvc.set_params(
                f0up_key=pitch_shift,
                f0method="rmvpe",
                index_rate=index_rate,
                filter_radius=filter_radius,
                resample_sr=0,
                rms_mix_rate=rms_mix_rate,
                protect=protect
            )

            
            # Run Inference
            logger.info("Running inference...")
            self.rvc.infer_file(input_audio_path, output_path)
            
            # Verify output was created
            if not os.path.exists(output_path):
                raise RuntimeError(f"Failed to create output file: {output_path}")
            
            output_size_mb = os.path.getsize(output_path) / (1024 * 1024)
            logger.info(f"✓ Voice conversion complete: {output_path} ({output_size_mb:.2f} MB)")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Voice conversion failed: {str(e)}")
            raise RuntimeError(f"Voice conversion failed: {str(e)}")
    
    def convert_with_auto_pitch(
        self,
        input_audio_path: str,
        model_path: str,
        index_path: str,
        output_path: str,
        target_gender: str = "neutral"
    ) -> str:
        """
        Convert vocals with automatic pitch detection and adjustment.
        
        Args:
            input_audio_path: Path to input vocals
            model_path: Path to RVC model
            index_path: Path to index file
            output_path: Path for output
            target_gender: Target gender for pitch adjustment ('male', 'female', 'neutral')
            
        Returns:
            str: Path to converted audio
        """
        # Auto-detect optimal pitch shift based on target gender
        pitch_map = {
            "male": -2,      # Lower pitch for male voices
            "female": 2,     # Higher pitch for female voices
            "neutral": 0     # No pitch shift
        }
        
        pitch_shift = pitch_map.get(target_gender, 0)
        
        return self.convert(
            input_audio_path=input_audio_path,
            model_path=model_path,
            index_path=index_path,
            output_path=output_path,
            pitch_shift=pitch_shift
        )



# Singleton instance
voice_converter = VoiceConverter()
