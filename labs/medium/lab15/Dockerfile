FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1 y student2
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2

# Crear directorios necesarios y configurar permisos
RUN mkdir -p /var/www/html/uploads/
RUN mkdir -p /opt/folder1/
RUN mkdir -p /opt/folder2/folder/

# Copiar scripts vulnerables a llamadas relativas
COPY check.sh /opt/folder1/check.sh
RUN chmod 754 /opt/folder1/check.sh
COPY clean.sh /opt/folder1/clean.sh
RUN chmod 754 /opt/folder1/clean.sh
RUN chown -R student2:student2 /opt/folder1/

# Crear archivo get_stats.sh
COPY get_stats.sh /opt/folder2/folder/get_stats.sh
RUN chmod 754 /opt/folder2/folder/get_stats.sh

# Crear archivo system_stats.sh
COPY system_stats.sh /opt/folder2/system_stats.sh
RUN chmod 754 /opt/folder2/system_stats.sh

# Configurar sudoers
RUN echo "student1 ALL=(student2) NOPASSWD: /opt/folder1/clean.sh" >> /etc/sudoers
RUN echo "student2 ALL=(root) NOPASSWD: /opt/folder2/system_stats.sh" >> /etc/sudoers

# Crear la flag solo accesible como root
RUN echo "FLAG{daf67742b58e2d6e752b5f2fac296b15}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc