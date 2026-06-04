FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 gcc libc6-dev john && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Copiar programa vulnerable a TOC TOU
COPY file_viewer.c /opt/file_viewer.c

# Compilar programa y asignar permiso SUID
RUN gcc -o /opt/file_viewer /opt/file_viewer.c && chmod u+s /opt/file_viewer

# Asignar contraseña débil a root (fácil de crackear)
RUN echo "root:armstrong" | chpasswd && sed -i 's|^root:[^:]*:|root:$1$K5x0ljPA$biVHlXWvNBoDdNdULf3nI0:|' /etc/shadow

# Crear diccionario con contraseñas comunes para que el usuario student pueda crackear el hash de la contraseña de root
COPY password_wordlist.txt /home/student/password_wordlist.txt
RUN chown student:student /home/student/password_wordlist.txt

# Crear la flag solo accesible como root
RUN mkdir -p /root/SeCr37_D1rEct0ry
RUN echo "FLAG{808e3ff34a32e42b709be69563a7d8b6}" > /root/SeCr37_D1rEct0ry/flag.txt && chmod 600 /root/SeCr37_D1rEct0ry/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc