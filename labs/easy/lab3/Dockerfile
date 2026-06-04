FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1 y student2
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2

# Asignar contraseña a root
RUN echo "root:3uGK@Mok03ef*erenS*+PA%Y:^$Pj~¿X" | chpasswd

# Enviar correo de root a student2 con la contraseña de root y permitir al usuario student1 leer dicho mail
COPY mail.txt /var/mail/student2
RUN chmod 644 /var/mail/student2

# Crear la flag solo accesible como root
RUN echo "FLAG{8dfdbcec0aadc915543e537b24c5a29c}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc