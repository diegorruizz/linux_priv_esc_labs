FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 cron netcat-openbsd john && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1 y student2
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2

# Crear carpetas necesarias
RUN mkdir -p /opt/folder1 && chown student1:student1 /opt/folder1 && chmod 751 /opt/folder1
RUN mkdir -p /opt/folder2/folder && chown root:student2 /opt/folder2 && chmod 750 /opt/folder2

# Script de mantenimiento que elimina archivos antiguos en /tmp
COPY clean_tmp.sh /opt/folder1/clean_tmp.sh
RUN chown student2:student2 /opt/folder1/clean_tmp.sh && chmod 754 /opt/folder1/clean_tmp.sh

# Tarea cron que ejecuta el script de limpieza cada minuto como el usuario student2
RUN echo "* * * * * student2 /opt/folder1/clean_tmp.sh" >> /etc/crontab

# Script de backup que recopila archivos definidos en una lista y los copia a /tmp/backup
COPY backup.sh /opt/folder2/backup.sh
RUN chmod 754 /opt/folder2/backup.sh

# Tarea cron que ejecuta el script de backup cada minuto con privilegios de root
RUN echo "* * * * * root /opt/folder2/backup.sh" >> /etc/crontab

# Lista inicial de archivos de logs para backup (configurable por el sistema)
RUN echo "$(find /var/log/ -type f -readable 2>/dev/null)" | tr ' ' '\n' > /opt/folder2/folder/file_list.txt && chmod 666 /opt/folder2/folder/file_list.txt

# Asignar contraseña débil a root (fácil de crackear)
RUN echo "root:chocolate" | chpasswd && sed -i 's|^root:[^:]*:|root:$1$WF1cYirK$GcgnnLS4iUmsjaLBtwur91:|' /etc/shadow

# Crear diccionario con contraseñas comunes para que el usuario student2 pueda crackear el hash de la contraseña de root
COPY password_wordlist.txt /home/student2/password_wordlist.txt
RUN chown student2:student2 /home/student2/password_wordlist.txt

# Crear la flag solo accesible como root
RUN mkdir -p /root/S3crEt_D1r3c70rY
RUN echo "FLAG{c7ab29515210933f3f28033a15c63973}" > /root/S3crEt_D1r3c70rY/flag.txt && chmod 600 /root/S3crEt_D1r3c70rY/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc

# Arrancar servicio cron
CMD ["cron", "-f"]