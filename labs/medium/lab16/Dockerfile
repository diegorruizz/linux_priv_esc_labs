FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 iproute2 gcc libc6-dev && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1, student2 y student3
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2 && useradd -m -s /bin/bash student3

# Crear carpetas individules para cada usuario
RUN mkdir -p /opt/folder1 && chown root:student1 /opt/folder1 && chmod 751 /opt/folder1
RUN mkdir -p /opt/folder2 && chown root:student2 /opt/folder2 && chmod 751 /opt/folder2
RUN mkdir -p /opt/folder3 && chown root:student3 /opt/folder3 && chmod 751 /opt/folder3

# Programa vulnerable a Path Hijacking (Sudo - Opción secure_path deshabilitada)
COPY network_info.c /opt/folder1/network_info.c
RUN gcc /opt/folder1/network_info.c -o /opt/folder1/network_info && rm /opt/folder1/network_info.c && chmod 754 /opt/folder1/network_info && chown student2:student2 /opt/folder1/network_info

# Programa vulnerable a Path Hijacking (Sudo - Opción secure_path Habilitada y Etiqueta SETENV)
COPY system_users_groups.sh /opt/folder2/system_users_groups.sh
RUN chmod 754 /opt/folder2/system_users_groups.sh && chown student3:student3 /opt/folder2/system_users_groups.sh

# Programa vulnerable a Path Hijacking (Binario SUID)
COPY system_info.c /opt/folder3/system_info.c
RUN gcc /opt/folder3/system_info.c -o /opt/folder3/system_info && rm /opt/folder3/system_info.c && chmod 4755 /opt/folder3/system_info

# Configurar sudoers
RUN echo "student1 ALL=(student2) NOPASSWD: /opt/folder1/network_info" >> /etc/sudoers
RUN echo "student2 ALL=(student3) NOPASSWD:SETENV: /opt/folder2/system_users_groups.sh" >> /etc/sudoers
RUN echo "Defaults:student1 !secure_path" >> /etc/sudoers

# Crear la flag solo accesible como root
RUN echo "FLAG{84207f28b6d4995b3a2c8f999ad2b184}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student3/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc