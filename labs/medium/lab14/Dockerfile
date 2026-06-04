FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1 y student2
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2

# Copiar scripts vulnerables a inyección de comandos
COPY user_finder.sh /opt/user_finder.sh
RUN chown student2:student2 /opt/user_finder.sh && chmod 754 /opt/user_finder.sh
COPY calculator.py /opt/calculator.py
RUN chmod 754 /opt/calculator.py

# Configurar sudoers
RUN echo "student1 ALL=(student2) NOPASSWD: /opt/user_finder.sh" >> /etc/sudoers
RUN echo "student2 ALL=(root) NOPASSWD: /opt/calculator.py" >> /etc/sudoers

# Crear la flag solo accesible como root
RUN echo "FLAG{318d069f7baf38141a567625f2681d61}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc