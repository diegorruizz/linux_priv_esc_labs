FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 e2fsprogs unzip && rm -rf /var/lib/apt/lists/*

# Crear usuario student y añadirlo al grupo disk
RUN useradd -m -s /bin/bash student && usermod -aG disk student

# Copiar sistema de ficheros del contenedor
COPY rootfs.zip /tmp/rootfs.zip
RUN unzip /tmp/rootfs.zip -d /var/backups && mv /var/backups/rootfs /var/backups/rootfs_backup && rm /tmp/rootfs.zip

# Dejar una pista a student
COPY note.txt /home/student/note.txt

# Crear la flag solo accesible como root
RUN echo "FLAG{6e67e074147eeae262a6fc60a010b5e8}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc