FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 john && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Asignar contraseña débil a root (fácil de crackear)
RUN echo "root:admin123" | chpasswd && sed -i 's|^root:[^:]*:|root:$1$wUXV.t0L$pSuCFOpZxEuGRQc6MuIRf0:|' /etc/shadow

# Asignar permiso de lectura a todos los usuarios del sistema
RUN chmod 644 /etc/shadow

# Crear diccionario con contraseñas comunes para que el usuario student pueda crackear el hash de la contraseña de root
COPY password_wordlist.txt /home/student/password_wordlist.txt
RUN chown student:student /home/student/password_wordlist.txt

# Crear la flag solo accesible como root
RUN echo "FLAG{577b7bf5e25a61df80fdc0dcdfdc2040}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc