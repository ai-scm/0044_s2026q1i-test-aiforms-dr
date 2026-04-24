import os
import re

def populate_config():
    template_path = '/tmp/config.template.yml'
    output_path = '/tmp/config.yml'
    env_path = '/tmp/.env'
    
    # Cargar variables de entorno desde .env si existe
    env_vars = {}
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    
    # También usar variables de entorno del sistema
    env_vars.update(os.environ)

    with open(template_path, 'r') as f:
        content = f.read()

    # Reemplazar valores dinámicamente
    # Esto asume que el template tiene los valores por defecto que queremos reemplazar
    replacements = {
        'admin@admin.com': env_vars.get('ADMIN_EMAIL'),
        'admin123': env_vars.get('ADMIN_PASSWORD'),
        'clave-super-secreta-para-prueba-local-12345': env_vars.get('SECRET_KEY'),
        'http://localhost:8080': env_vars.get('URL_ROOT')
    }

    for old, new in replacements.items():
        if new:
            content = content.replace(old, new)

    with open(output_path, 'w') as f:
        f.write(content)
    print(f"Configuración generada exitosamente en {output_path}")

if __name__ == "__main__":
    populate_config()
