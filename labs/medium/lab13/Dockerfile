FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 libcap2-bin john && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1 y student2
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2

# Asegurar que solo student2 pueda utilizar Python3
RUN chown root:student2 "$(readlink -f /usr/bin/python3)" && chmod 750 "$(readlink -f /usr/bin/python3)"

# Asegurar que solo student1 pueda utilizar Gzip
RUN chown root:student1 /usr/bin/gzip && chmod 750 /usr/bin/gzip

# Asignar la capability CAP_SETUID a Python
RUN setcap cap_setuid=eip "$(readlink -f /usr/bin/python3)"

# Asignar la capability CAP_DAC_OVERRIDE a Gzip
RUN setcap cap_dac_override=eip /usr/bin/gzip

# Asignar contraseña débil a student2 (fácil de crackear)
RUN echo "student2:wolverine" | chpasswd && sed -i 's|^student2:[^:]*:|student2:$1$At/mzH95$8iHu6tSsAhiHi181aLAYd1:|' /etc/shadow

# Crear diccionario con contraseñas comunes para que el usuario student1 pueda crackear el hash de la contraseña del usuario student2
COPY password_wordlist.txt /home/student1/password_wordlist.txt
RUN chown student1:student1 /home/student1/password_wordlist.txt

# Crear la flag solo accesible como root
RUN mkdir -p /root/s3cr3t_d1r3ct0ry
RUN echo "FLAG{a4ab99222bcd99a35398dd42acab31dd}" > /root/s3cr3t_d1r3ct0ry/flag.txt && chmod 600 /root/s3cr3t_d1r3ct0ry/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc