"""Safe-zone checker for WeChat red-packet covers."""

from hongbao_cover.geometry import check_image
from hongbao_cover.spec import load_spec

__version__ = "0.4.0"
__all__ = ["__version__", "check_image", "load_spec"]
