FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Asignar contraseña a root
RUN printf 'root:i8KPkO4Q76s7mcELRPu082pJOarolWs5\n' | chpasswd

# Crear historial de bash con la contraseña de root entre los comandos
COPY bash_history.txt /home/student/.bash_history
RUN chown student:student /home/student/.bash_history

# Crear la flag solo accesible como root
RUN echo "FLAG{593ac500154608c33cf892727416fa2a}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc