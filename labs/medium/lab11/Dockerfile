FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 john && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Dejar pista sobre como escalar privilegios
RUN echo 'Can you use this file to read something more confidential?' > /home/student/secret.txt && chown student:student /home/student/secret.txt

# Configurar sudoers
RUN echo "student ALL=(root) NOPASSWD: /usr/bin/cat /home/student/secret.txt" >> /etc/sudoers

# Asignar contraseña débil a root (fácil de crackear)
RUN echo "root:jessica" | chpasswd && sed -i 's|^root:[^:]*:|root:$1$glEBJQXj$GwotGqJ5UbYK92QvLNkKU1:|' /etc/shadow

# Crear diccionario con contraseñas comunes para que el usuario student pueda crackear el hash de la contraseña de root
COPY password_wordlist.txt /home/student/password_wordlist.txt
RUN chown student:student /home/student/password_wordlist.txt

# Crear la flag solo accesible como root
RUN mkdir -p /root/seCR37_dir3t0rY
RUN echo "FLAG{013146d65009c0e3ab0750270e4bafc4}" > /root/seCR37_dir3t0rY/flag.txt && chmod 600 /root/seCR37_dir3t0rY/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc