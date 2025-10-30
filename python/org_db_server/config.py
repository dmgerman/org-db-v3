"""Configuration management for org-db server."""
import logging
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings

# Set up logging for this module
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s:%(name)s:%(message)s')
logger = logging.getLogger(__name__)

# Database directory name
DB_DIR = "org-db"

class Settings(BaseSettings):
    """Application settings."""

    # Server
    host: str = "127.0.0.1"
    port: int = 8765

    # Custom database directory (can be set via CLI or environment variable)
    db_dir: Optional[str] = None

    # Databases - separated for performance and size management
    # Main database: metadata, headlines, links, properties, FTS5
    db_path: Path = Path.home() / DB_DIR / "org-db-v3.db"
    # Semantic search database: text chunks and embeddings (with libsql vector search)
    semantic_db_path: Path = Path.home() / DB_DIR / "org-db-v3-semantic.db"
    # Image search database: images and CLIP embeddings (with libsql vector search)
    image_db_path: Path = Path.home() / DB_DIR / "org-db-v3-images.db"

    # Embedding models
    default_embedding_model: str = "all-MiniLM-L6-v2"
    default_clip_model: str = "clip-ViT-B-32"

    # Indexing for org files - using aggressive chunking to reduce DB size
    org_chunk_method: str = "fixed"  # "paragraph" or "fixed"
    org_chunk_size: int = 2048  # Aggressive: larger chunks = fewer embeddings
    org_chunk_overlap: int = 200  # Overlap for context

    # Feature flags
    enable_linked_files: bool = False  # Disabled to prevent database bloat

    # Linked file limits (to prevent database bloat)
    max_linked_file_size_mb: int = 20  # Skip files larger than this (0 = no limit)
    max_linked_file_chunks: int = 50   # Limit chunks per file (0 = no limit)
    linked_file_chunk_size: int = 2048  # Larger chunks = fewer embeddings
    linked_file_chunk_overlap: int = 200

    def __init__(self, **data):
        """Initialize settings and compute database paths based on db_dir."""
        logger.debug(f"Initializing Settings with data: {data}")
        super().__init__(**data)

        # Override paths if custom db_dir provided
        if self.db_dir:
            logger.info(f"Settings: Using custom database directory: {self.db_dir}")
            base_dir = Path(self.db_dir)
            self.db_path = base_dir / "org-db-v3.db"
            self.semantic_db_path = base_dir / "org-db-v3-semantic.db"
            self.image_db_path = base_dir / "org-db-v3-images.db"
        else:
            logger.info(f"Settings: Using default database directory: {self.db_path.parent}")

        logger.debug(f"Settings: Database paths:")
        logger.debug(f"  db_path: {self.db_path}")
        logger.debug(f"  semantic_db_path: {self.semantic_db_path}")
        logger.debug(f"  image_db_path: {self.image_db_path}")

        # Ensure database directories exist
        logger.debug(f"Settings: Creating database directories if needed...")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Settings: Created/verified directory: {self.db_path.parent}")
        self.semantic_db_path.parent.mkdir(parents=True, exist_ok=True)
        self.image_db_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info("Settings: Initialization complete")

    class Config:
        env_prefix = "ORG_DB_"


def init_settings(db_dir: Optional[str] = None) -> Settings:
    """Initialize and return settings with optional custom db_dir.

    Args:
        db_dir: Custom database directory path. If provided, all _path attributes
                will use this directory instead of the default.

    Returns:
        Settings instance with initialized paths.
    """
    logger.debug(f"init_settings() called with db_dir={db_dir}")
    return Settings(db_dir=db_dir)


# Create default settings instance with optional ORG_DB_DB_DIR from environment
import os
custom_db_dir = os.environ.get("ORG_DB_DB_DIR")
logger.debug(f"Creating default settings instance... (ORG_DB_DB_DIR={custom_db_dir})")
settings = init_settings(db_dir=custom_db_dir)
logger.debug("Default settings instance created successfully")
