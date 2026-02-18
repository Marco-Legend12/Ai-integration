import os
import shutil
from typing import Optional
from app.core.config import settings


class FileHandler:
    def __init__(self):
        """Initialize file handler with configured directories"""
        self.recordings_dir = settings.RECORDINGS_DIR
        self.transcripts_dir = settings.TRANSCRIPTS_DIR
        self.processed_dir = settings.PROCESSED_DIR
        
        # Create directories if they don't exist
        os.makedirs(self.recordings_dir, exist_ok=True)
        os.makedirs(self.transcripts_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)
    
    def save_file(self, file_content: bytes, filename: str, directory: str = "recordings") -> str:
        """Save file to specified directory and return full path"""
        if directory == "recordings":
            target_dir = self.recordings_dir
        elif directory == "transcripts":
            target_dir = self.transcripts_dir
        elif directory == "processed":
            target_dir = self.processed_dir
        else:
            target_dir = self.recordings_dir
            
        file_path = os.path.join(target_dir, filename)
        
        with open(file_path, "wb") as f:
            f.write(file_content)
            
        return file_path
    
    def get_file_path(self, filename: str, directory: str = "recordings") -> str:
        """Get full path for a file"""
        if directory == "recordings":
            return os.path.join(self.recordings_dir, filename)
        elif directory == "transcripts":
            return os.path.join(self.transcripts_dir, filename)
        elif directory == "processed":
            return os.path.join(self.processed_dir, filename)
        else:
            return os.path.join(self.recordings_dir, filename)
    
    def file_exists(self, filename: str, directory: str = "recordings") -> bool:
        """Check if file exists"""
        file_path = self.get_file_path(filename, directory)
        return os.path.exists(file_path)
    
    def delete_file(self, filename: str, directory: str = "recordings") -> bool:
        """Delete file and return success status"""
        try:
            file_path = self.get_file_path(filename, directory)
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    def move_file(self, source_filename: str, dest_filename: str, 
                  source_dir: str = "recordings", dest_dir: str = "processed") -> bool:
        """Move file from source to destination directory"""
        try:
            source_path = self.get_file_path(source_filename, source_dir)
            dest_path = self.get_file_path(dest_filename, dest_dir)
            
            if os.path.exists(source_path):
                shutil.move(source_path, dest_path)
                return True
            return False
        except Exception:
            return False
    
    def get_file_size(self, filename: str, directory: str = "recordings") -> Optional[int]:
        """Get file size in bytes"""
        try:
            file_path = self.get_file_path(filename, directory)
            if os.path.exists(file_path):
                return os.path.getsize(file_path)
            return None
        except Exception:
            return None