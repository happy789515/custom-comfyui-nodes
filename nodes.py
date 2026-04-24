from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image

#  ComfyUI Modules
import folder_paths


class SaveImageToRelativePath:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "image": ("IMAGE", ),
                "relative_path": ("STRING", {"default": "my-custom-nodes"}),
            },
            "optional": {
                "filename_prefix": ("STRING", {"default": "image"}),
            }
        }

    OUTPUT_NODE = True
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("image", "saved_directory")
    FUNCTION = "save_image"
    CATEGORY = "CustomNodesTemplate"

    def save_image(self,
                   image,
                   relative_path: str,
                   filename_prefix: str = "image") -> Tuple[object, str]:
        output_root = Path(folder_paths.get_output_directory()).resolve()
        requested_path = Path(relative_path.strip() or ".")

        if requested_path.is_absolute():
            raise ValueError("relative_path must be a relative path inside the ComfyUI output directory.")

        target_dir = (output_root / requested_path).resolve()

        #  Block path traversal outside the ComfyUI output directory.
        if output_root not in target_dir.parents and target_dir != output_root:
            raise ValueError("relative_path must stay inside the ComfyUI output directory.")

        target_dir.mkdir(parents=True, exist_ok=True)

        safe_prefix = self._sanitize_filename(filename_prefix)

        for index, image_tensor in enumerate(image):
            pil_image = self._tensor_to_pil(image_tensor)
            file_path = target_dir / f"{safe_prefix}_{index + 1:04d}.png"
            pil_image.save(file_path, format="PNG")

        return (image, str(target_dir))

    def _tensor_to_pil(self, image_tensor) -> Image.Image:
        image_array = image_tensor.cpu().numpy()
        image_array = np.clip(image_array * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(image_array)

    def _sanitize_filename(self, filename: str) -> str:
        cleaned = "".join(char if char.isalnum() or char in ("-", "_") else "_" for char in filename.strip())
        return cleaned or "image"
