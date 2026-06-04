FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuario student y añadirlo al grupo sudo
RUN useradd -m -s /bin/bash student && echo "student:V?6)3Zp#V%s>d~7}OJLYuH3>/bcsNwsf" | chpasswd && usermod -aG sudo student

# Crear un archivo con la contraseña del usuario student
RUN echo "Current password: V?6)3Zp#V%s>d~7}OJLYuH3>/bcsNwsf" > /home/student/password.txt && chown student:student /home/student/password.txt

# Crear la flag solo accesible como root
RUN echo "FLAG{29df76ba9da7335b1106cfd3c9bd9d28}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc