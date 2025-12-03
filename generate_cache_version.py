#!/usr/bin/env python3
"""
🔄 AUTO CACHE BUSTING PARA ARCHIVOS ESTÁTICOS
Este script genera un hash único basado en el último commit
para versionar automáticamente archivos CSS/JS y forzar
la actualización de caché en cada deploy.
"""

import os
import hashlib
import subprocess
from datetime import datetime

def get_git_commit_hash():
    """Obtiene el hash del último commit de git"""
    try:
        result = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], 
                              capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except:
        # Fallback usando timestamp si git no está disponible
        return hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]

def update_version_file():
    """Actualiza el archivo de versión para cache busting"""
    commit_hash = get_git_commit_hash()
    # Evitar conflicto entre f-string y Django template syntax
    version_content = f"""# Auto-generated cache busting version
# DO NOT EDIT MANUALLY - Generated on each deploy

STATIC_VERSION = "{commit_hash}"
DEPLOY_TIMESTAMP = "{datetime.now().isoformat()}"

# Para usar en templates: {{% load static %}}
# <link rel="stylesheet" href="{{% static 'css/styles.css' %}}?v={{{{ STATIC_VERSION }}}}">
"""
    
    with open('abcpet_app/version.py', 'w') as f:
        f.write(version_content)
    
    print(f"✅ Cache busting version actualizada: {commit_hash}")
    return commit_hash

if __name__ == "__main__":
    version = update_version_file()
    print(f"🚀 Deploy version: {version}")
