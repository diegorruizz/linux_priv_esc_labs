FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 cron && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Tarea cron vulnerable a wildcard injection
RUN echo "* * * * * root cd /tmp && tar czf /var/backups/tmp.tgz *" >> /etc/crontab

# Crear la flag solo accesible como root
RUN echo "FLAG{2bd8be910150d83830c79554fe9b35e6}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc

# Arrancar servicio cron
CMD ["cron", "-f"]