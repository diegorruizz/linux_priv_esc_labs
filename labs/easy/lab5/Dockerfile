FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Asignar contraseña a root
RUN echo "root:uQywwHgyM#GiZ_*eexEKVOLlXrrhiGXi" | chpasswd

# Crear un backup de config.php en /var/backups con permisos incorrectos
COPY config.php /var/backups/config.php.bak
RUN chmod 644 /var/backups/config.php.bak

# Crear la flag solo accesible como root
RUN echo "FLAG{07865e834f4e2ceea9f2142a88dff4d8}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc