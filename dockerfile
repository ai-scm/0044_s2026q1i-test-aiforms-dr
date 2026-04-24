FROM jhpyle/docassemble:latest

# Copiar archivos de configuración y scripts de construcción
COPY config.template.yml /tmp/config.template.yml
COPY build_config.py /tmp/build_config.py
COPY .env /tmp/.env
COPY validator.py /tmp/validator.py

# Generar configuración config.yml a partir del template
RUN python3 /tmp/build_config.py

# Asegurar que el directorio de configuración existe y copiar el archivo
# Docassemble lee la configuración de este lugar por defecto
RUN mkdir -p /usr/share/docassemble/config && \
    cp /tmp/config.yml /usr/share/docassemble/config/config.yml && \
    chmod 644 /usr/share/docassemble/config/config.yml

# Instalar el paquete zip
COPY mi-paquete.zip /tmp/mi-paquete.zip
RUN /usr/share/docassemble/local3.12/bin/pip install /tmp/mi-paquete.zip

# Instalar validator.py en el namespace del paquete para que 'modules: - .validator' funcione
RUN PACKAGE_DIR=$(/usr/share/docassemble/local3.12/bin/python3 -c "import docassemble.SpdProdFormsSIOCSAS as pkg; import os; print(os.path.dirname(pkg.__file__))") && \
    cp /tmp/validator.py ${PACKAGE_DIR}/validator.py

# Copiar preguntas y plantillas externas a la ubicación de datos de Docassemble
# Esto es necesario si los archivos no están incluidos correctamente en el .zip
RUN mkdir -p /usr/share/docassemble/webapp/docassemble/webapp/data/questions /usr/share/docassemble/webapp/docassemble/webapp/data/templates
COPY questions/validador_csv.yml /usr/share/docassemble/webapp/docassemble/webapp/data/questions/
COPY templates/informe_template.docx /usr/share/docassemble/webapp/docassemble/webapp/data/templates/

# Limpieza de archivos temporales
RUN rm -rf /tmp/config.* /tmp/build_config.py /tmp/.env /tmp/mi-paquete.zip /tmp/validator.py

EXPOSE 80

# NOTA: Eliminamos el CMD personalizado para usar el predeterminado de la imagen base (jhpyle/docassemble).
# La imagen base ya tiene configurado el arranque de supervisord con todos los servicios necesarios
# (Postgres, Redis, Nginx, etc.). Sobrescribirlo sin la configuración exacta causa errores de inicio.
# El comando por defecto suele ser similar a: 
# CMD ["supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]