FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Asignar la misma contraseña a student y root
RUN echo "student:V?6)3Zp#V%s>d~7}OJLYuH3>/bcsNwsf" | chpasswd && echo "root:V?6)3Zp#V%s>d~7}OJLYuH3>/bcsNwsf" | chpasswd

# Crear un archivo con la contraseña del usuario student
RUN echo "Current password: V?6)3Zp#V%s>d~7}OJLYuH3>/bcsNwsf" > /home/student/password.txt && chown student:student /home/student/password.txt

# Crear la flag solo accesible como root
RUN echo "FLAG{4513846c78d42a5cdbcafec202e069c7}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc