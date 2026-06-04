FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 openssh-server && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /var/run/sshd

# Crear usuarios student1 y student2
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2

# Crear claves SSH para student2
RUN mkdir -p /home/student2/.ssh && \
    ssh-keygen -t rsa -b 4096 -f /home/student2/.ssh/id_rsa -N "" && \
    cat /home/student2/.ssh/id_rsa.pub > /home/student2/.ssh/authorized_keys && \
    chown -R student2:student2 /home/student2/.ssh && chmod 644 /home/student2/.ssh/id_rsa

# Crear claves SSH para root
RUN mkdir -p /root/.ssh && \
    ssh-keygen -t rsa -b 4096 -f /root/.ssh/id_rsa -N "" && \
    cat /root/.ssh/id_rsa.pub > /root/.ssh/authorized_keys && \
    chmod 700 /root/.ssh && \
    chmod 600 /root/.ssh/authorized_keys

# Permitir a student1 ver carpetas personales de student2
RUN chmod +rx /home/student2

# Crear un backup de la clave id_rsa de root en /var/backups con permisos incorrectos
RUN cat /root/.ssh/id_rsa > /var/backups/id_rsa.bak && chown root:student2 /var/backups/id_rsa.bak && chmod 640 /var/backups/id_rsa.bak

# Dejar una pista para el usuario student2 para que descubra más fácil el backup
COPY note.txt /home/student2/note.txt

# Crear la flag solo accesible como root
RUN echo "FLAG{d91bfbbab6ad7d0d612d4dab3ce15d8c}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc

# Arrancar servicio ssh
CMD ["/usr/sbin/sshd", "-D"]