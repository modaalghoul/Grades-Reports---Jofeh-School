import PyInstaller.__main__
import os
from config import APP_NAME


def build_executables():
    # Build main application
    PyInstaller.__main__.run([
        'main.py',
        '--name=' + APP_NAME,
        '--onefile',
        '--noconsole',
        '--icon=resources/iconpng.png',
        '--hidden-import=pysqlite2',
        '--hidden-import=mx.DateTime',
        '--add-data=resources;resources',  # Add any additional resources your app needs
        '--add-data=database;database'  # Add database folder

    ])

if __name__ == "__main__":
    build_executables() 