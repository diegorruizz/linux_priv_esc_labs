FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1, student2 y student3
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2 && useradd -m -s /bin/bash student3

# Crear carpetas individules para cada usuario
RUN mkdir -p /opt/folder1 && chown root:student1 /opt/folder1 && chmod 751 /opt/folder1
RUN mkdir -p /opt/folder2 && chown root:student2 /opt/folder2 && chmod 751 /opt/folder2
RUN mkdir -p /opt/folder3 && chown root:student3 /opt/folder3 && chmod 1771 /opt/folder3

# Programa vulnerable a Python Library Hijacking (Permiso de escritura en el módulo)
RUN chmod 666 "$(python3 -c 'import random; print(random.__file__)')"
COPY random_number_generator.py /opt/folder1/random_number_generator.py
RUN chmod 754 /opt/folder1/random_number_generator.py && chown student2:student2 /opt/folder1/random_number_generator.py

# Programa vulnerable a Python Library Hijacking (Sudo — Etiqueta SETENV)
COPY base64_encoder.py /opt/folder2/base64_encoder.py
RUN chmod 754 /opt/folder2/base64_encoder.py && chown student3:student3 /opt/folder2/base64_encoder.py

# Programa vulnerable a Python Library Hijacking (Permiso de escritura en una ruta prioritaria del sys.path)
COPY net_info.py /opt/folder3/net_info.py
RUN chmod 754 /opt/folder3/net_info.py

# Configurar sudoers
RUN echo "student1 ALL=(student2) NOPASSWD: $(which python3) /opt/folder1/random_number_generator.py" >> /etc/sudoers
RUN echo "student2 ALL=(student3) NOPASSWD:SETENV: $(which python3) /opt/folder2/base64_encoder.py" >> /etc/sudoers
RUN echo "student3 ALL=(root) NOPASSWD: $(which python3) /opt/folder3/net_info.py" >> /etc/sudoers

# Crear la flag solo accesible como root
RUN echo "FLAG{6c1a2d3f5cdb61539adf2c98ceb6a803}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc